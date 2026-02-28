# Observability & Failure Transparency Lock

## Logging Rules (Enforced)
1. **Never log cryptographic properties**: Private keys, exact payload contents (PII), full token strings, and signature bytes are absolutely prohibited from `stdout`/`stderr`.
2. **Log formats frozen**: All logs use a fixed ingestion-friendly schema `<timestamp> - <module> - <level> - <event>`.

## Transparency Examples
```log
2026-02-28 10:00:22 - InsightBridge - INFO - Processing incoming authorization request
2026-02-28 10:00:23 - InsightBridge - INFO - Fetching fresh JWKS from Core Endpoint
2026-02-28 10:00:24 - InsightBridge - WARNING - Algorithm mismatch attempt - Strict DENY triggered
```

**Failure Reason Delivery Constraint**: 
The failure reason passed out of bounds (e.g. to HTTP APIs) is generic enough to not leak server versions or explicit crypto faults beyond `Tampered JWT` or `Algorithm Mismatch`. It is completely transparent to the Flow platform but opaque to network attackers.
