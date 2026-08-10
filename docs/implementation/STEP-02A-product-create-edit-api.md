# STEP 02A — Product Create/Edit API

Status: CURRENT

## Goal

Create, hydrate, and partially edit a Product aggregate for the RV Wood Admin while preserving approved domain invariants.

## Scope

- `POST /api/v1/admin/products`
- `GET /api/v1/admin/products/{product}`
- `PATCH /api/v1/admin/products/{product}`

## Out of Scope

List/search/filter, delete, category CRUD, uploads, auth/RBAC, STEP 2B, orders, customers, projects, discounts, reviews, reports, dashboard, quotes, cart, checkout, payments, shipping, and frontend.

## Business Decisions

PATCH mutates only supplied fields/aggregates. Empty category IDs clear categories. Empty variant/image lists do not delete. Inventory null is a no-op. Variant SKU null clears an image association. Exactly one active default is required. Money is integer Toman; quote-required price may be null.

## Django Architecture Decisions

Store/Patch and read serializers are separate. Aggregate validators project final state. ProductWriter owns atomic writes and row locks. A selector owns the bounded edit query. AdminAPIView is the future auth/RBAC boundary.

## Database Impact / Ownership

No schema change. Writes use existing unmanaged mappings and database constraints.

## API Endpoints

Responses preserve `data/meta.request_id` and `error/meta.request_id`. Create is 201; show/PATCH are 200; invalid data is 422; missing is 404; integrity races are safe 409.

## Validation Rules

Validate required create fields, categories, slug/SKU/path uniqueness, collection bounds, bounded JSON, default variants, prices, compare-at price, dimensions/unit, made-to-order lead time, custom dimensions, inventory, image primary state, and nested ownership.

## Security Status

All three endpoints currently use AllowAny with no production authentication/RBAC. They are not production-secure and must not receive production traffic.

## Files Created / Modified

- `apps/catalog/api/`
- `apps/catalog/validators.py`, `apps/catalog/selectors.py`
- `apps/catalog/services/product_writer.py`
- `apps/core/api.py`, `apps/core/schema.py`
- `tests/api/test_admin_products.py`
- `tests/integration/test_postgresql_contract.py`
- `openapi.yaml`

## Tests and parity matrix

| Feature | Laravel | Django | Actually Executed |
|---|---:|---:|---|
| Create Product aggregate | Yes | Yes | Both locally |
| Transaction rollback | Yes | Yes | Both locally |
| Categories attach/sync/clear | Attach/sync | Attach/sync/clear | Django clear locally |
| Variant create/update | Yes | Yes | Both locally |
| Inventory create/update/omit | Yes | Yes | Both locally |
| Image metadata/variant link | Yes | Yes | Both locally |
| Duplicate SKU | Yes | Yes | Both locally |
| Active default invariant | Yes | Yes | Both locally |
| Integer/compare pricing | Yes | Yes | Django locally |
| Quote-required null price | Yes | Yes | Django locally |
| Dimensions/unit | Yes | Yes | Both locally |
| PATCH omission | Yes | Yes | Both locally |
| Explicit nullable clearing | Partial | Yes | Django locally |
| Ownership boundaries | Yes | Yes | Both locally |
| Safe 409 conflict | Yes | Yes | Both locally |
| PostgreSQL locks/partial indexes | DB-designed | DB-designed | No |

## Known Limitations

No deletion semantics, list endpoint, upload transport, authentication, or real PostgreSQL concurrency validation.

## Deferred Work

STEP 2B and all future admin/auth/media work remain deferred.

## Debugging Map

- Parsing/serialization: `apps/catalog/api/serializers.py`
- Validation: `apps/catalog/validators.py`
- Transactions/defaults: `apps/catalog/services/product_writer.py`
- Query graph: `apps/catalog/selectors.py`
- Envelopes/errors: `apps/core/`
- Contract: `openapi.yaml`
- Tests: `tests/api/test_admin_products.py`

## PostgreSQL Validation Status

Not executed. Validate JSONB/check constraints, partial unique indexes, row locks, concurrent SKU/default writes, FK actions, and sequences.
