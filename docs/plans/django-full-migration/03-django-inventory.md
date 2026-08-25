# Django inventory

Status: PLANNED

## Application map

| App | Implemented | Classification |
|---|---|---|
| `core` | request IDs, envelopes/errors, health/readiness/ping, logging, configuration checks | COMPLETE foundation; runtime validation pending |
| `catalog` | Category/Product/Variant/Image models; Product serializers, validator, selector, writer, create/show/PATCH | PARTIAL |
| `inventory` | Inventory model/invariants nested in Product | PARTIAL |
| `projects` | Project/Image/join models | PLANNED API |
| `content` | BlogPost model | PLANNED API |
| accounts/orders/media/tasks | Not present | MISSING |

## Current routes

| Method | Path | Current auth | State |
|---|---|---|---|
| GET | `/up` | public | Implemented |
| GET | `/ready` | public | Implemented |
| GET | `/api/v1/ping` | public | Implemented |
| POST | `/api/v1/admin/products` | `AllowAny` | Implemented but unsafe for exposure |
| GET | `/api/v1/admin/products/{id}` | `AllowAny` | Implemented but unsafe for exposure |
| PATCH | `/api/v1/admin/products/{id}` | `AllowAny` | Implemented but unsafe for exposure |

Product request/response details are captured in [Product domain migration](12-product-domain-migration.md). OpenAPI declares only these six routes and explicitly anonymous Product security.

## Schema status

- Ten business tables are represented by models.
- `LEGACY_SCHEMA_MANAGED=False` in local/production and true in isolated tests.
- No app migration packages or migration history exist.
- Standard Django auth/contenttypes/sessions/admin apps are not installed.
- Django therefore cannot bootstrap RV Wood from an empty PostgreSQL database and does not own the existing schema.

## Product strengths

- Atomic create and PATCH.
- Product row locking and nested-row locking on update.
- Final-state aggregate validation and safe ownership checks.
- Category synchronization and nested variant/inventory/image metadata writes.
- Stable request-ID success/error envelopes and normalized 404/405/409/415/422/500 behavior.

## Product limitations

- No list/search/filter/sort/pagination/delete.
- No category discovery/CRUD.
- No auth/permissions.
- No upload; image `path` is metadata only.
- No nested deletion semantics: empty variant/image arrays preserve existing rows.
- No derived public display price, availability, image URL, rating/review totals, or timestamps in responses.

## Configuration and runtime

Django settings read `DATABASE_URL` and `REDIS_URL`. Production fails closed when required configuration is absent. The standalone Django Compose is aligned with those variables; the shared root Compose is not fully aligned and currently includes Laravel processes.

Redis is used only as Django cache/readiness. There is no Celery setup, session backend, throttling, or coordination subsystem yet.

## Test status

- Extensive SQLite domain/service/API/schema tests.
- A PostgreSQL-marked test proves only `select version()`; it does not test Product tables, transactions, constraints, or concurrency.
- Redis readiness behavior is tested with locmem/mocking, not a real Redis runtime.
- Current docs report Docker was unavailable during prior implementation validation.

## Existing plan relationship

STEP 00, STEP 01, and STEP 02A are current implementation records. STEP 03A is planning only and leaves strategy undecided. This migration plan resolves the broader target as unified custom User plus session/BFF transport; implementation must update or supersede STEP 03A through an approved change rather than silently mixing both plans.
