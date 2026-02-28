# Sovereign Stack Integration Certification

**DATE**: 2026-02-28
**AUTHOR**: Vijay (InsightBridge Owner)
**STATUS**: FULL-SPECTRUM INTEGRATION COMPLETE

## 1. Trust Boundary Diagram
```mermaid
graph TD
    User([User Entity]) -->|Presents Token| IB(InsightBridge)
    
    subgraph Sovereign Stack Trust Boundary
        IC(InsightCore - Issuer Authority)
        IB
        IF(InsightFlow - Telemetry Ingestion)
        B(Bucket - Artifact Persistence)
    end
    
    IB -- "1. Fetches JWKS" --> IC
    IB -- "2. Validates RS256/Iss/Aud" --> IB
    IB -- "3. Ingests Decision" --> IF
    IB -- "4. Persists Hash/ID" --> B
```

## 2. Cross-System Endpoints
* **InsightCore (Key Auth)**: `.well-known/jwks.json` [Target: `https://insight-core.sovereign.local/.well-known/jwks.json`]
* **InsightFlow (Telemetry)**: `/ingest` [Target: `https://insight-flow.sovereign.local/ingest`]
* **Bucket (Persistence)**: `/persist` [Target: `https://storage.sovereign.local/persist`]
* **InsightBridge (Ingress)**: `Token Enforcer Endpoint` (Local evaluation, no downstream persistence before telemetric assurance).

## 3. Failure Guarantees
- **No silent drops**: Any failure in generating logs for Flow, connecting to Flow, or persisting via the Bucket triggers an immediate Exception. The pipeline fails closed mapping to HTTP 500 equivalent.
- **No fallback secrets**: `HS256` or symmetric static keys are strictly banned. InsightBridge relies purely on `RS256` and asymmetric key material dynamically discovered from the trusted Issuer. No `kid` matching means immediate denial. Missing key leads to 1 rotation attempt, then fail closed.
- **Fail Closed Guarantee**: All exceptions (InvalidIssuer, TamperedSignature, Expired) convert natively into explicit DENY results in telemetry.

## 4. What Is Frozen
- **Algorithms allowed**: ONLY `RS256`
- **Issuer matching**: STRICTLY `https://insight-core.sovereign.local`
- **Audience matching**: STRICTLY `insight-bridge`
- **Cross-Developer API Contracts** (See `STACK_CONTRACT_v1.0.md`) 
- **Telemetry payloads and Event Schemas**
- **Observability rules**: No cryptomaterial/PII is logged.

## 5. Known Limitations
- Current iteration strictly relies on exact-match for rotation. The 5-minute cache timeout introduces up to a 5-minute latency if many `Kid` cache misses repeatedly attempt forced refreshes.
- If InsightCore drops entirely, the system fails closed as designed, but tokens issued prior (but unexpired) will also fail verification if Bridge memory cache clears. (Hard dependency).
- No embedded WAF/Anti-Bot logic beyond immediate cryptographic verification; replay protection mapping and rate-limiting require ingress-level or Flow-level correlation.

**Sign-off**: *Vijay / InsightBridge Architect*
