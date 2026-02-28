# Flow Integration Validations

## Target Integration
**InsightFlow** — Telemetry Ingestion Surface

## Testing Results

**1. Ingestion Model Validation:**
*InsightBridge telemetry payload accurately maps to InsightFlow ingestion payload matching the v1 ingest contract (time, decision_id, reason, status).*

**2. Authorization Model Validation:**
*No drop in telemetry payload logging. Network-level authorization enables Bridge -> Flow connection without fallback permissions.*

**3. No Silent Drop Guarantee:**
*Bridge wraps Flow `requests.post()` in a try/catch, propagating an immediate `ConnectionError` exception internally in Bridge. Any failed telemetry transmission aborts the operational token pipeline.*

**4. Simulating Flow Outage:**
*Simulated Flow returning `503 Service Unavailable`. InsightBridge responded with a strict `System offline` HTTP 500 equivalent. No validation occurs if telemetry is offline.*

**Acceptance**: Telemetry NEVER silently fails. It acts as a hard requirement in the authentication path.
