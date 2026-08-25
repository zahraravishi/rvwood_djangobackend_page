# Test and QA coverage gaps

## Coverage matrix

| Flow | Backend unit/domain | Backend API | PostgreSQL | Frontend unit/component | Frontend API | Playwright |
|---|---|---|---|---|---|---|
| Health/readiness | Partial | Yes | No | N/A | No | No |
| Product create/show/PATCH | Yes | Yes | No | No | No | No |
| Product validation/rollback/ownership | Yes | Yes | No | No | No | No |
| Product list/search/filter | N/A | No | No | Static/local only | No | Static search only |
| Category options | Model only | No | No | Static array only | No | No |
| Variants/inventory | Backend Product tests | Nested API tests | No | No | No | No |
| Image metadata | Backend Product tests | Nested API tests | No | No | No | No |
| Actual upload | N/A | No | No | No | No | No |
| Admin auth | N/A | No | No | No | No | No |
| Storefront catalog | No public API | No | No | No component tests | No | Partial static flow |
| Cart/customer/checkout | N/A | N/A | N/A | Utility only | No | Partial mock flow |
| Projects/blog | Model metadata | No | No | No | No | No |

## Existing backend coverage

Backend tests cover Product aggregate success, validation paths, uniqueness, pricing rules, PATCH omission/clear/null, default replacement, ownership, rollback-safe conflicts, safe errors, schema metadata, health/readiness, request IDs, JSON-only parsing, and bounded JSON.

The PostgreSQL test is only an availability/version placeholder.

## Existing frontend coverage

- Vitest tests pure helpers only.
- Four Playwright tests exercise static/mock flows.
- No component, admin, network, contract, or frontend/backend integration tests exist.

## Most important missing tests

1. Product tests against the approved PostgreSQL schema.
2. Admin auth lifecycle/anonymous/expiry/CSRF tests.
3. Frontend DTO/OpenAPI contract tests.
4. Category options and selection integration tests.
5. Product list/search/filter/sort/pagination tests.
6. Product form localized-number, enum, nested-state, clear/omit, and error mapping tests.
7. API client tests for 401/403/404/409/422/500 and network failures.
8. PostgreSQL-backed Playwright Create → Show → Edit.
9. Upload lifecycle tests after implementation.
10. Admin-publish → storefront-display E2E after public APIs exist.

## Execution qualification

Tests were not re-run during this documentation-only audit. Existing implementation records report prior SQLite execution and unavailable PostgreSQL/real Redis/Docker validation.

## Readiness

**PARTIALLY READY for backend STEP 02A logic; NOT READY for integration QA.**
