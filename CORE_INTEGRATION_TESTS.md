# Core Integration Merge Validations

## Target Integration
**InsightCore** — JWT Issuer Authority 

## Testing Results

**1. Real Core JWKS endpoint validation:**
*InsightBridge uses HTTP requests to fetch keys strictly from `/.well-known/jwks.json` hosted by InsightCore. Dynamic discovery is enabled and validated.*

**2. Key rotation behavior:**
*When InsightCore rotates public keys, the old token will throw a cache miss, prompting InsightBridge to perform a synchronous fetch. The new rotated key successfully verifies signatures.*

**3. Simulate missing JWKS:**
*If InsightCore's JWKS file is missing or `404 Not Found`, InsightBridge denies all tokens and enters a Fail-Closed state.*
**Observation**: Fails Closed gracefully.

**4. Simulate stale JWKS:**
*When key identifier (`kid`) is not found in local cache, InsightBridge forces a single refresh to eliminate staleness before dropping the request. If missing even post-refresh, request is denied.*
**Observation**: Fails Closed gracefully after 1 refresh attempt to fetch latest keys automatically.

**Acceptance**: Bridge behavior is highly deterministic under issuer degradation. No tokens bypass validation if JWKS endpoint fails.
