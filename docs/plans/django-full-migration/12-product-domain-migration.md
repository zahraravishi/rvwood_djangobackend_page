# Product domain migration

Status: PLANNED

## Parity state

Product Create/Show/PATCH is the only meaningful Laravel business API and has a substantial Django counterpart. It is **PARTIAL**, not cutover-ready: auth is absent, real PostgreSQL behavior is not tested, no frontend consumer exists, schema remains Laravel-owned, uploads/list APIs are missing, and the exact contract differences have not been frozen in a parity suite.

## Aggregate fields

| Concern | Laravel/Django current support | Migration action |
|---|---|---|
| Core | name, slug, descriptions, bounded technical JSON, care/install, SEO/sort | Preserve contract |
| Pricing | six pricing modes; optional pricing unit; integer Toman | Preserve; public derived price is separate |
| Fulfillment | ready-made/made-to-order, lead time, custom order/dimensions | Preserve invariants |
| Publication | active/featured plus draft/published and published_at | Define public visibility rule and publication permission |
| Categories | many-to-many ID synchronization | Add category selection/read API |
| Variants | SKU, attributes/material/color/finish, dimensions/unit, price, flags | Preserve nested IDs and default invariant |
| Inventory | tracking, quantity, reserved, threshold, backorder | Keep reserved read-only; prove concurrent operations |
| Images | path metadata, order, primary, optional variant | Replace raw upload flow with MediaAsset references while preserving legacy paths |

## Current create rules

Required Product fields: `name`, `slug`, `pricing_mode`, `fulfillment_type`, `custom_order_enabled`, `customizable_dimensions`, `is_active`, `is_featured`, `status`, and a non-empty `variants` array. New variants require SKU/default/active; price is required unless quote-required. Exactly one active default is required. Dimensions require a unit. Made-to-order requires lead time. Compare-at exceeds price.

PATCH preserves omitted values. Supplied nested IDs must belong to the Product. Empty categories clears categories; empty variants/images currently do not delete. This omission/null/empty/deletion behavior must stay explicit in OpenAPI and UI.

## Known frontend mismatch

The design reference treats category as one label, SKU/material/dimensions/stock as product-level, has weight/brand/tax/shipping/discount fields absent from Django, and omits required slug/pricing mode/fulfillment/active/featured/default-variant fields. It selects local files while the API accepts JSON path metadata. There is no Next.js create/edit route.

Implementation must build an aggregate form against Django rather than submitting the mock shape. Product edit requires GET hydration, nested IDs, field-path errors, conflict handling, unsaved changes, and an explicit delete workflow if deletion is approved.

## Remaining Product APIs

- Protected admin list with search, categories/status/activity/featured/fulfillment filters, deterministic sort, and page-number pagination.
- Category lookup/management needed by the form.
- Public published list/detail by slug with a purpose-built projection.
- Availability projection derived from active default/variants and inventory/backorder rules.
- Featured query.
- Media upload/association lifecycle.

## Public projection decisions

Do not expose the admin edit aggregate wholesale. Return resolved media URLs, display/default price and compare-at, category summaries, selected active variants, availability, fulfillment/lead-time information, and sanitized public content. Add read-only `rating_average` and `review_count` fields to replace current frontend fixtures; initial values may be migrated as reviewed data, but customer review submission is post-MVP unless separately approved. Popular sorting uses a documented deterministic order such as review count, rating, then ID.

## PostgreSQL parity gates

Run both implementations against disposable equivalent PostgreSQL snapshots and compare normalized responses/final rows for create, partial patch, category clear, nested create/update, ownership failures, invalid default/primary rules, duplicate races, rollback, money/decimal/timezone/JSON values, and concurrent updates. Approved intentional differences (auth, Accept handling, stronger locking) are recorded instead of normalized away.

## Product slice exit

Schema history adopted; admin auth/RBAC enforced; list/create/show/edit/category/media contracts published; PostgreSQL and concurrency tests pass; admin Next.js list/create/edit uses real data; 401/403/404/409/422/500/loading/empty states pass; route observes acceptable errors/latency; Laravel Product routes are then retired.
