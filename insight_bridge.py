import jwt
import requests
import hashlib
import time
import logging

# OBSERVABILITY & FAILURE TRANSPARENCY LOCK
# Ensure no secrets are logged.
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("InsightBridge")

class InsightBridge:
    def __init__(self, core_url, flow_url, bucket_url):
        self.core_url = core_url
        self.flow_url = flow_url
        self.bucket_url = bucket_url
        self.expected_issuer = "https://insight-core.sovereign.local"
        self.expected_audience = "insight-bridge"
        # STRICT CRYPTOGRAPHIC BOUNDARY
        self.allowed_algs = ["RS256"]
        self.jwks_cache = {}
        self.jwks_last_fetched = 0

    def _fetch_jwks(self):
        try:
            resp = requests.get(f"{self.core_url}/.well-known/jwks.json", timeout=2)
            resp.raise_for_status()
            self.jwks_cache = resp.json()
            self.jwks_last_fetched = time.time()
        except Exception as e:
            logger.error("Failed to fetch JWKS from Core")
            raise

    def _get_public_key(self, kid):
        if time.time() - self.jwks_last_fetched > 300: # 5 min cache
            self._fetch_jwks()
        
        for key in self.jwks_cache.get("keys", []):
            if key["kid"] == kid:
                return jwt.algorithms.RSAAlgorithm.from_jwk(key)
        
        # Simulate stale JWKS missing key -> force refresh once
        self._fetch_jwks()
        for key in self.jwks_cache.get("keys", []):
            if key["kid"] == kid:
                return jwt.algorithms.RSAAlgorithm.from_jwk(key)
                
        raise ValueError("Key not found in JWKS")

    def _send_telemetry(self, decision_id, status, reason):
        payload = {
            "decision_id": decision_id,
            "status": status,
            "reason": reason,
            "timestamp": time.time()
        }
        try:
            resp = requests.post(f"{self.flow_url}/ingest", json=payload, timeout=2)
            resp.raise_for_status()
        except Exception as e:
            logger.error("Flow ingestion failed. Failsafe: Telemetry never silently fails.")
            # In a sovereign stack, if telemetry fails, we might fail the request
            raise ConnectionError("Telemetry failure")

    def _persist_artifact(self, decision_id, claim_hash):
        try:
            resp = requests.post(f"{self.bucket_url}/persist", json={"decision_id": decision_id, "hash": claim_hash}, timeout=2)
            resp.raise_for_status()
        except Exception as e:
            logger.error("Bucket persistence failed.")
            raise ConnectionError("Persistence failure")

    def enforce(self, token):
        decision_id = hashlib.sha256(str(time.time()).encode()).hexdigest()[:16]
        
        try:
            unverified_header = jwt.get_unverified_header(token)
            if unverified_header.get("alg") not in self.allowed_algs:
                raise jwt.InvalidAlgorithmError("Algorithm downgrade/mismatch attempt")
                
            kid = unverified_header.get("kid")
            if not kid:
                raise ValueError("Missing kid in token header")
                
            public_key = self._get_public_key(kid)
            
            # Boundary lock validation
            decoded = jwt.decode(
                token,
                public_key,
                algorithms=self.allowed_algs,
                issuer=self.expected_issuer,
                audience=self.expected_audience,
                options={
                    "verify_signature": True, 
                    "verify_exp": True, 
                    "verify_iss": True, 
                    "verify_aud": True
                }
            )
            
            claim_hash = hashlib.sha256(str(decoded).encode()).hexdigest()
            
            # Telemetry & Persistence must succeed
            self._send_telemetry(decision_id, "PERMIT", "Valid Sovereign JWT")
            self._persist_artifact(decision_id, claim_hash)
            
            return {"status": "PERMIT", "decision_id": decision_id, "claims": decoded}

        except jwt.ExpiredSignatureError:
            self._send_telemetry(decision_id, "DENY", "Expired JWT")
            return {"status": "DENY", "reason": "Expired JWT"}
        except jwt.InvalidIssuerError:
            self._send_telemetry(decision_id, "DENY", "Wrong issuer")
            return {"status": "DENY", "reason": "Wrong issuer"}
        except jwt.InvalidAudienceError:
            self._send_telemetry(decision_id, "DENY", "Wrong audience")
            return {"status": "DENY", "reason": "Wrong audience"}
        except jwt.InvalidAlgorithmError:
            self._send_telemetry(decision_id, "DENY", "Algorithm downgrade/mismatch attempt")
            return {"status": "DENY", "reason": "Algorithm downgrade/mismatch attempt"}
        except jwt.InvalidSignatureError:
            self._send_telemetry(decision_id, "DENY", "Tampered JWT")
            return {"status": "DENY", "reason": "Tampered JWT"}
        except ConnectionError as ce:
            return {"status": "ERROR", "reason": str(ce)}
        except Exception as e:
            return {"status": "ERROR", "reason": "System offline or internal error"}
