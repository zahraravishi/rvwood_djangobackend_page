# Laravel inventory

Status: PLANNED

## Routed capabilities

| Capability | Evidence | Classification | Disposition |
|---|---|---|---|
| Informational root | `routes/web.php` | LEGACY | Retire; no target API need |
| Liveness/readiness | `HealthController`, routes | ACTIVE / REQUIRED | Preserve operational semantics in Django |
| Versioned ping | `routes/api.php` | ACTIVE / REQUIRED | Django counterpart exists |
| Admin Product create/show/PATCH | `ProductController`, `WriteProduct` | ACTIVE / REQUIRED | Complete Django parity and cut over |

No category, auth, storefront, project, blog, upload, cart, order, checkout, payment, shipping, discount, review, contact, or newsletter route is registered.

## Product implementation

Laravel has an atomic Product aggregate writer and FormRequest validation for Product fields, categories, variants, inventory, and image metadata. `ProductResource` returns the aggregate. The three routes are unauthenticated because request authorization returns true and no auth middleware is attached.

Standalone Category, ProductVariant, Inventory, and ProductImage request/resource classes are scaffolding without registered controllers/routes. `ProductListResource.php` is empty. They are **UNUSED**, not API capability.

## Models and schema

| Table group | Laravel artifact | Current meaning |
|---|---|---|
| Framework | `users`, password reset, sessions | Schema/config scaffolding; no routed auth |
| Framework | cache, cache locks | Cache infrastructure |
| Framework | jobs, batches, failed jobs | Queue infrastructure; no application jobs found |
| Catalog | categories, products, category_product, product_variants, product_images | Active Product domain schema |
| Inventory | inventories | Active nested Product aggregate schema |
| Projects | projects, project_images, product_project | Seeded/modelled, no API |
| Content | blog_posts | Seeded/modelled, no API |

Migrations contain PostgreSQL-specific checks, partial unique indexes, JSONB, foreign keys, composite join-table primary keys, and integer-Toman fields. Existing data is unknown and must be treated as real.

## Runtime responsibilities

- Redis cache is exercised by readiness.
- Redis session and queue configuration exists, but no routed login/session flow or application job was found.
- Root Compose starts a Laravel queue worker despite the absence of application Jobs/Events/Listeners.
- Local/S3 filesystem configuration exists, but no upload/storage application call was found.
- SMS/payment fake-driver configuration and production safety checks exist; there is no actual provider integration.
- The default console `inspire` schedule is not a business scheduled task.

## API conventions

- Success: `data` plus `meta.request_id`.
- Error: `error` plus `meta.request_id`.
- JSON Accept enforcement returns 406 when JSON is not accepted.
- Product validation is 422; conflicts 409; missing Product 404.

Django intentionally accepts normal `Accept: */*`; this compatible relaxation is the target and Laravel's strict 406 behavior will not be copied.

## Tests

Laravel tests cover platform responses, Product aggregate behavior, schema constraints, reference seeders, and production safety. There are no auth/public catalog/media/commerce tests because those capabilities are not implemented.

## Historical documentation classification

Laravel docs describe OTP, cart, orders, checkout, payments, media, public catalog, and other target ideas. They are product-scope reference, not evidence of implementation. Statements that Laravel remains the production target or that no admin API exists are outdated relative to the approved migration and current routes.

## Retirement classification

| Artifact | Classification |
|---|---|
| Product routes/business logic | MUST MIGRATE, then retire |
| Health/ping | ALREADY MIGRATED in shape; parity gates remain |
| Business migrations | MUST TRANSFER ownership safely |
| Framework auth/cache/job tables | UNKNOWN DATA; preserve until classified |
| Queue worker | CAN RETIRE after drain proof |
| Unrouted request/resource scaffolding | CAN RETIRE with archive |
| Source repository | ARCHIVE, do not immediately delete |
