# JWT Boundary Lock Certification (InsightBridge)

## Overview
This document certifies the cryptographic enforcement boundary implemented in InsightBridge (Vijay). 

## Enforcement Rules
1. **Algorithms**: Hardcoded to `algorithms=["RS256"]`. The `HS256` constant and fallback logic have been strictly removed. Any token with an algorithm other than RS256 is immediately rejected (Algorithm Downgrade attempt).
2. **Issuer Validation**: Enforced strict issuer matching against `https://insight-core.sovereign.local`. Requests with mismatched or missing issuers are firmly rejected.
3. **Audience Validation**: Enforced audience lock `audience="insight-bridge"`. Tokens not explicitly minted for this audience are rejected.
4. **Behavior**: The boundary fails closed. There are no demo bypasses or unvalidated fallbacks. 

## Acceptance Outcomes
* **Wrong Issuer**: Rejected (`InvalidIssuerError`).
* **Wrong Audience**: Rejected (`InvalidAudienceError`).
* **Wrong Algorithm**: Rejected (`InvalidAlgorithmError`).

**Status**: LOCKED AND VERIFIED
