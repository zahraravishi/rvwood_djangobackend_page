# Test parity plan

Status: PLANNED

## Current coverage matrix

| Flow | Laravel tests | Django domain/unit | Django API | PostgreSQL integration | Frontend unit/integration | Playwright real E2E |
|---|---:|---:|---:|---:|---:|---:|
| health/ping | Yes | Yes | Yes | No real dependency suite | No | No |
| Product create/show/PATCH | Yes | Yes | Yes (SQLite) | No; version query only | No | No |
| schema constraints | Yes | SQLite metadata | Indirect | No | N/A | No |
| auth/RBAC | No | No | No | No | Mock only | Mock OTP only |
| media upload | No | No | No | No | No | No |
| public catalog/content | No | No | No | No | Static utilities | Static pages only |
| cart/favorites | No | No | No | No | Local utility/provider | Mock/localStorage |
| orders/checkout/payment | No | No | No | No | Mock only | Mock/static only |

## Per-slice proof stack

1. Laravel characterization tests when migrating actual Laravel behavior.
2. Django domain/validator/service tests.
3. Django API/envelope/auth/error tests.
4. Real PostgreSQL schema, transaction, constraint, query, and concurrency tests.
5. Real Redis/session tests and background-job tests only where those capabilities are used.
6. OpenAPI schema validation and Laravel/Django normalized contract comparison where applicable.
7. Frontend DTO/client/component integration tests.
8. Playwright through BFF/Django/PostgreSQL/Redis.
9. Manual QA for accessibility, visual behavior, operational dashboards, and provider sandbox.

No endpoint is migrated merely because it returns 200.

## Highest-priority missing tests

- Product parity fixtures comparing request, response, final database graph, rollback, and intentional differences.
- Product PostgreSQL duplicate/default/primary/ownership/concurrent PATCH tests.
- Empty migration bootstrap and restored-clone adoption fingerprint tests.
- Admin session/CSRF/401/403/inactive/permission tests through BFF.
- Media validation/object lifecycle/orphan cleanup and authorization tests.
- Public visibility/filter/sort/pagination/search/cache invalidation tests.
- Guest/customer cart merge, server repricing, ownership, and reload tests.
- Order state, idempotent checkout/payment callback, oversell prevention, reconciliation, and worker redelivery tests.
- Zero-Laravel dependency scan and final Compose smoke test.

## Test data

Maintain minimal deterministic fixtures representing every enum/mode, multi-category Product, multiple variants, tracked/untracked/backorder inventory, primary/variant images, draft/future/published visibility, Persian search normalization, and edge money/time values. Sanitized production-shape fixtures supplement—not replace—synthetic edge cases.

## Release gate

Store exact image/commit/config, test output, schema fingerprint, failed/retried cases, performance baseline, and manual sign-off per cutover. Quarantined/flaky tests cannot satisfy a gate.
