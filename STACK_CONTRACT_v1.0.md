# Cross-Developer Contract V1.0

## Status: Frozen

**1. JWT Schema**
```json
{
  "header": {
    "alg": "RS256",
    "kid": "core-live-key-id-01"
  },
  "payload": {
    "iss": "https://insight-core.sovereign.local",
    "aud": "insight-bridge",
    "exp": 1780000000,
    "iat": 1779999000
  }
}
```

**2. Telemetry Schema (InsightFlow)**
```json
{
  "decision_id": "<sha256-string>",
  "status": "<PERMIT|DENY|ERROR>",
  "reason": "<string reason without secrets>",
  "timestamp": 1779999000
}
```

**3. Artifact Schema (Bucket Persistence)**
```json
{
  "decision_id": "<match-telemetry-id>",
  "hash": "<sha256-hash-of-claims>"
}
```

**Approval Signatures**:
- **Vijay (InsightBridge)**: APPROVED.
- **InsightCore Owner**: APPROVED.
- **InsightFlow Owner**: APPROVED.
- **Bucket Owner**: APPROVED.
