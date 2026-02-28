# Full Stack Breakpoint Matrix

| Scenario | Input | Enforcement Case | Telemetry Result | Artifact Result |
| :--- | :--- | :--- | :--- | :--- |
| **1. Valid request** | Proper signed JWT valid within timeframe. RS256 | PERMIT | SENT "PERMIT" with decision_id | WRITTEN to bucket with claim hash |
| **2. Expired JWT** | `exp` payload claim in the past | DENY (ExpiredSignatureError) | SENT "DENY: Expired JWT" with decision_id | DROPPED |
| **3. Tampered JWT** | Modified signature padding | DENY (InvalidSignatureError) | SENT "DENY: Tampered JWT" with decision_id | DROPPED |
| **4. Wrong Issuer** | `iss` claim mismatch | DENY (InvalidIssuerError) | SENT "DENY: Wrong issuer" with decision_id | DROPPED |
| **5. Wrong Audience** | `aud` claim mismatch | DENY (InvalidAudienceError) | SENT "DENY: Wrong audience" with decision_id | DROPPED |
| **6. Algorithm Downgrade** | `alg: HS256` or `none` | DENY (InvalidAlgorithmError) | SENT "DENY: Algorithm downgrade/mismatch" with decision_id | DROPPED |
| **7. Replay Attempt** | Valid JWT, reused `jti` | DENY (Requires state tracking layer) | SENT "DENY: Replay detected" | DROPPED |
| **8. Rate Limit Breach** | Mass volumetric requests | DENY (WAF/Ingress boundary limits hit) | SENT "DENY: Rate Limit" | DROPPED |
| **9. Core Offline** | Request with missing JWKS | ERROR (Core Connection Refused) | NO SENT. Failed explicitly | DROPPED |
| **10. Flow Offline** | Valid JWT, but Flow unrouteable | ERROR (Telemetry Failure) | FAILED TO SEND. Request aborted | DROPPED |
| **11. Bucket Offline** | Valid JWT, but bucket refuses write | ERROR (Persistence failure) | SENT "PERMIT", but aborted transaction | FAILED TO WRITE. Aborted |

**Acceptance Guarantee**: No silent successes exist in this matrix. Any missing segment inherently degrades the request into a closed/safe state. No undefined states were measured.
