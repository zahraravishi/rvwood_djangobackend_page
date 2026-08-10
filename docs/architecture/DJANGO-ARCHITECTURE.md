# RV Wood Django architecture

Status: CURRENT

## Module boundaries

- **core** owns HTTP envelopes, exceptions, request IDs, health, logging, shared publication state, bounded JSON, schema helpers, and the future admin permission boundary.
- **catalog** owns Product, Category, ProductVariant, ProductImage, catalog validation, selectors, and Product Create/Edit.
- **inventory** owns variant Inventory and stock invariants.
- **projects** maps Project, ProjectImage, and ProductProject.
- **content** maps BlogPost.

Future accounts, orders, discounts, reviews, reporting, and quote modules are created only when their approved work begins.

## Request and write flow

`URL -> AdminAPIView -> input serializer -> aggregate validator -> ProductWriter -> database -> selector -> output serializer -> envelope`

Views perform HTTP orchestration only. Validators project final aggregate state and return field-addressable errors. ProductWriter owns the transaction, locks the product during PATCH, enforces ownership/default invariants again, and converts integrity races to a safe conflict. Selectors centralize the edit-form query graph and prevent N+1 reads.

## Transactions and concurrency

Create and PATCH are atomic. PATCH locks the product row with `select_for_update()`; nested rows are locked when updated. PostgreSQL uniqueness/check constraints remain the final defense for SKU, one default, one primary image, dimensions, pricing, and inventory bounds. Concurrency behavior still requires real PostgreSQL execution.

## API contract

Success responses use `data + meta.request_id`; errors use `error + meta.request_id`. DRF JSON parsing/rendering is authoritative. JSON bodies are required, `Accept: */*` is valid, validation is 422, ownership/not-found is safe, constraint races are generic 409, and unexpected failures are generic 500.

## Configuration

Settings are split into base, local, test, and production. Local may read `.env`; production uses process environment and fails for missing secrets, hosts, database, or Redis. UTC is mandatory. The browser boundary remains same-origin Next.js/BFF, so broad CORS is not enabled.

## Database ownership

**CURRENT:** Laravel migrations created the shared schema. Django models are unmanaged in local/production and managed only for isolated test schema creation.

**TARGET:** freeze Laravel schema changes; fingerprint a PostgreSQL clone including columns, types, defaults, checks, indexes, foreign keys, sequences, and data; create exact initial Django migrations; validate them on empty and cloned databases; fake the baseline only after full comparison; then switch Django to managed ownership and prohibit Laravel migrations. `--fake-initial` alone is insufficient.

## Authentication and permissions

The shared AdminAPIView is deliberately the single integration point. It currently uses no authentication and AllowAny; therefore admin endpoints are not production-secure. A future approved step must install admin authentication and RBAC here and add object/action permissions without rewriting catalog services.

## Media boundary

ProductImage and ProjectImage store metadata/path references only. Upload transport, object storage, transformations, and deletion lifecycle remain a later media subsystem.

## Testing

SQLite covers domain, validator, service, API, ownership, envelope, and isolated schema behavior. PostgreSQL-marked tests cover real database semantics when available. Generated OpenAPI is committed and validated. Laravel tests are parity reference only.
