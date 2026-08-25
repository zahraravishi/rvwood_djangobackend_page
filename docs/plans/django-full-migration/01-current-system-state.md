# Current system state

Status: PLANNED

## Executive state

The system has backend Product aggregate parity foundations but no end-to-end real-data product flow. Laravel and Django both expose health, ping, and unauthenticated Product Create/Show/PATCH. Django maps the ten business tables but is unmanaged in local/production and has no migrations. The Next.js frontend performs no HTTP calls and uses static arrays/localStorage.

## Capability counts

Counts are used instead of a synthetic percentage:

- **Routes:** 6 of 7 actual Laravel routes have a path-level Django counterpart. Contract/DB cutover is not proven on PostgreSQL.
- **Business schema:** 10 of 10 Laravel business tables have Django model mappings; 0 of 10 are owned by Django migrations.
- **Frontend consumers:** 0 frontend features call Django or Laravel.
- **Authentication:** 0 implemented auth endpoints in either active API; Laravel has framework tables/config only.
- **Public APIs:** 0 product/category/project/blog read endpoints.
- **Uploads:** 0 actual binary upload endpoints; both Product implementations persist image metadata/path only.
- **Commerce:** UI/local state exists, but no routed Laravel or Django commerce API.

## Current deployment topology in source

The root `backend/compose.yaml` declares Laravel, a Laravel queue worker, Django, PostgreSQL, and Redis. The standalone Django Compose declares Django/PostgreSQL/Redis. Root Compose supplies split `DB_*` variables to Django although Django settings read `DATABASE_URL`, and it healthchecks `/up` rather than readiness. These must be corrected only in the approved runtime step.

## Ownership map

| Responsibility | Current owner | Target owner | State |
|---|---|---|---|
| Business schema migrations | Laravel migrations | Django migrations | BLOCKED by fingerprint/adoption work |
| Product aggregate API | Laravel and Django implementations | Django | PARTIAL; PostgreSQL/auth/frontend gates open |
| Authentication | None in routed APIs | Django | MISSING |
| RBAC | None in routed APIs | Django | MISSING |
| Storefront data | Frontend static files | Django public read APIs | MISSING |
| Cart/favorites | Browser localStorage | Django/PostgreSQL | DJANGO ONLY work |
| Orders/checkout/payment | Mock/static frontend behavior | Django/PostgreSQL; background runtime only when required | DJANGO ONLY work |
| Image metadata | PostgreSQL ProductImage/ProjectImage | Django | PARTIAL |
| Binary media | Static frontend assets/config scaffolding | Django storage boundary | MISSING |
| Cache/readiness | Laravel and Django Redis clients | Django | PARTIAL |
| Queue worker | Laravel worker configured; no application jobs | No target worker yet | RETIRE; select a Django background runtime only for a concrete later use case |

## What is already migrated

- `/up`, `/ready`, and `/api/v1/ping` equivalents.
- Product POST, GET-by-ID, and PATCH-by-ID route and envelope foundations.
- Product aggregate models, validation, selection, transaction writer, nested categories/variants/inventory/image metadata.
- Request IDs, bounded JSON, safe error envelopes, production settings checks.

## What is not yet migrated or built

- Managed Django schema/history and empty-database bootstrap.
- PostgreSQL Product parity/concurrency evidence.
- Admin/customer identity, sessions, CSRF endpoints, permissions.
- Category management, Product list/search/filter/sort/pagination.
- Public catalog, projects, blog.
- Real media upload/storage lifecycle.
- Cart/favorites, orders, checkout, payment, contact/newsletter APIs.
- Frontend API client/BFF and all real-data integration.
- Any background worker/scheduler required by a later approved asynchronous capability; none belongs to the baseline.

## Immediate conclusion

The current migration state is **PARTIAL at the backend foundation and NOT CUT OVER anywhere**. The first approved implementation slice must establish reproducible evidence and runtime/auth foundations before exposing Product writes.
