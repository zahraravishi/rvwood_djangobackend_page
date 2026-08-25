# Django backend inventory

## Apps and schema status

| App | Current capability | API capability |
|---|---|---|
| `core` | envelopes, errors, request ID, health, readiness, logging, bounded JSON, schema helpers | `/up`, `/ready`, `/api/v1/ping` |
| `catalog` | Category, Product, ProductVariant, ProductImage; Product validation/selector/writer | Product Create/Show/PATCH only |
| `inventory` | one-to-one variant Inventory model and constraints | Nested Product write/read only; no inventory endpoint |
| `projects` | Project, ProjectImage, ProductProject models | None |
| `content` | BlogPost model | None |

All domain models inherit unmanaged status from `TimeStampedModel` when `LEGACY_SCHEMA_MANAGED=False` (base/local/production). Join models explicitly use the same setting. Test settings set it to true so isolated SQLite tables are created. There are no `migrations/` packages in any app and Django is not the current schema owner.

Notably, `django.contrib.auth`, sessions, admin, contenttypes, and Django’s standard user model are not installed.

## Domain capability

### Product aggregate

- Product: names/descriptions, bounded technical JSON, care/installation text, pricing/fulfillment modes, custom-order flags, lead time, active/featured/publication fields, sort and SEO, categories.
- Variant: unique SKU, attributes/material/color/finish, four dimensions plus measurement unit, integer-Toman price/compare-at, default/active/sort.
- Inventory: tracking, quantity, reserved quantity, threshold, backorder.
- Images: metadata path, alt text, order, primary flag, optional variant association.
- Writer: atomic create/update, product row lock on update, nested ownership checks, category synchronization, variant/inventory/image upsert-like writes.
- No aggregate deletion semantics; empty variant/image arrays do not delete.

### Category, projects, and content

Models exist, but no serializers, selectors/services, views, URLs, or APIs exist for category discovery/management, projects, project images, or blog posts.

## Implemented endpoints

All endpoints use JSON success `{ "data": ..., "meta": { "request_id": string } }` and errors `{ "error": { "code", "message", "fields"?, "details"? }, "meta": { "request_id" } }`. No endpoint requires authentication.

| Method | Path | Auth | Request | Response | Status/tests |
|---|---|---|---|---|---|
| GET | `/up` | None | None | service, `ok`, version | Implemented; platform API test |
| GET | `/ready` | None | None | service, `ready`, DB/cache dependency map; 503 on failure | Implemented; success/cache-failure tests (SQLite/locmem) |
| GET | `/api/v1/ping` | None | None | service, `ok`, version | Implemented; platform/request-ID tests |
| POST | `/api/v1/admin/products` | **None (`AllowAny`)** | `StoreProductRequest` aggregate below | 201 Product detail envelope | Implemented; extensive SQLite API/service tests |
| GET | `/api/v1/admin/products/{product}` | **None (`AllowAny`)** | integer path ID | 200 Product detail envelope | Implemented; create/show and 404 tests |
| PATCH | `/api/v1/admin/products/{product}` | **None (`AllowAny`)** | partial aggregate fields | 200 Product detail envelope | Implemented; omission, clear, nested update/ownership/default tests |

Unsupported methods are normalized to 405. Non-JSON Product request bodies return 415. Validation returns 422, domain/integrity conflict 409, not found 404, and unknown exceptions a safe 500.

## Product create request shape

Top-level required fields are:

```json
{
  "name": "string <= 200",
  "slug": "string <= 220",
  "pricing_mode": "fixed|starting_from|per_unit|per_meter|per_square_meter|quote_required",
  "fulfillment_type": "ready_made|made_to_order",
  "custom_order_enabled": true,
  "customizable_dimensions": false,
  "is_active": true,
  "is_featured": false,
  "status": "draft|published",
  "variants": []
}
```

At least one variant is required. Each new variant requires `sku`, `is_default`, and `is_active`; price is required except for quote-required pricing. Exactly one variant must be both active and default. If any dimension is present, `measurement_unit` is required. A made-to-order product requires `production_lead_time_days`. Customizable dimensions require custom ordering.

Optional top-level fields: `short_description`, `description`, `technical_specifications`, `care_instructions`, `installation_notes`, `pricing_unit`, `production_lead_time_days`, `published_at`, `sort_order`, `seo_title`, `seo_description`, `category_ids` (max 20 distinct valid numeric IDs), and `images` (max 50).

Variant fields: `name`, `sku`, bounded `attributes`, `material`, `color`, `finish`, `thickness`, `width`, `height`, `depth`, `measurement_unit`, `price`, `compare_at_price`, `is_default`, `is_active`, `sort_order`, and nested `inventory` (`track_inventory`, `quantity`, `low_stock_threshold`, `allow_backorder`). `reserved_quantity` is read-only.

Image fields: `product_variant_id` or `variant_sku`, `path`, `alt_text`, `sort_order`, `is_primary`. A new image requires path; create requires its primary flag. These are metadata fields, not multipart upload fields.

PATCH uses the same fields but all are optional; supplied nested items update by ID or create without ID. Omitting aggregates preserves them. Empty categories clear categories; empty variant/image lists do not delete them.

## Product response shape

The Product detail `data` includes all modeled top-level API fields plus:

- `categories`: `{id, name, slug}[]`;
- `variants`: full variant objects with decimal dimensions serialized as strings and nested inventory including `reserved_quantity`;
- `images`: `{id, product_variant_id, path, alt_text, sort_order, is_primary}[]`.

It does not include timestamps, a derived display price, a resolved image URL, availability, rating, reviews, or pagination metadata.

## OpenAPI

`openapi.yaml` declares exactly the six endpoints above. Product operations explicitly declare anonymous security (`security: - {}`). No auth security scheme or pagination schema exists.

## Tests and validation status

- SQLite: domain metadata, managed test schema, Product writer, validation, API/envelopes, ownership, rollback, and platform behaviors.
- PostgreSQL: only a marker test that skips unless PostgreSQL is configured and then runs `select version()`. It does not exercise Product tables or invariants.
- Redis: readiness logic is tested using locmem and a mocked failure; current docs state real Redis was not executed.
- Docker: current docs state runtime was unavailable; the audit host also lacks the Docker CLI.

## Current implementation documents and plans

- STEP 00, STEP 01, STEP 02A are marked CURRENT and align with code.
- STEP 03A Admin Authentication is a **PLANNED** documentation package only. Candidate login/logout/me endpoints and strategy evaluation are not an implemented or finalized contract.
- Product list/search/filter (“STEP 2B”), uploads, and later modules are explicitly deferred.
