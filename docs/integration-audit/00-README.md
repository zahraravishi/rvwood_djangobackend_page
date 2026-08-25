# RV Wood frontend ↔ Django integration audit

Audit date: 2026-08-25
Scope: `frontend` and `backend/django`
Mode: documentation and gap analysis only

## Verdict

The product is **NOT READY** for frontend/backend integration as a complete working flow.

The Django Product Create/Show/PATCH aggregate API is a substantial backend foundation, but the frontend contains no API client or HTTP calls, its admin area contains only a shell/dashboard, and its Product Create screen is only a standalone design-reference mock. The storefront, customer login, cart, checkout, projects, and blog all use static arrays, local state, or browser storage. No real frontend-to-Django connection exists.

## Evidence rules

- Current source code is authoritative.
- `openapi.yaml` is used to confirm the current Django HTTP contract.
- Django implementation records are treated as context and cross-checked against code.
- The Laravel repository was not inspected as an implementation target and was not modified.
- Generated folders and dependency trees were excluded.
- No dependency was installed and no migration or infrastructure command was run.
- Tests were source-audited, not re-run during this read-only audit. Prior execution claims are identified as such when taken from current implementation records.
- Runtime observation on the audit host found no listener on ports 3000, 8001, 5432, or 6379; Docker CLI was unavailable. This is an observation, not a repository defect by itself.

## Documents

1. [Current system map](01-current-system-map.md)
2. [Frontend inventory](02-frontend-inventory.md)
3. [Backend inventory](03-backend-inventory.md)
4. [Frontend/backend matrix](04-frontend-backend-matrix.md)
5. [Product Create/Edit gap](05-product-create-edit-gap.md)
6. [Authentication gap](06-authentication-gap.md)
7. [Media/upload gap](07-media-upload-gap.md)
8. [API contract mismatches](08-api-contract-mismatches.md)
9. [Runtime/infrastructure gaps](09-runtime-infrastructure-gaps.md)
10. [Test coverage gaps](10-test-coverage-gaps.md)
11. [Prioritized gap list](11-prioritized-gap-list.md)
12. [Recommended integration roadmap](12-recommended-integration-roadmap.md)

## Classification vocabulary

- **MATCH**: implemented contracts align.
- **PARTIAL MATCH**: related capability exists, but translation or missing parts remain.
- **MISMATCH**: both sides express the concern incompatibly.
- **FRONTEND ONLY**: UI/state exists without a Django capability.
- **BACKEND ONLY**: Django capability exists but the frontend does not consume it.
- **NOT IMPLEMENTED**: neither an approved usable UI nor API exists.

“Exists” does not mean “connected.” Design-reference HTML is reported separately from the Next.js application.
