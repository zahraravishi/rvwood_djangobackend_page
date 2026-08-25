# Recommended integration roadmap

## Guiding sequence

The smallest existing backend capability is Product aggregate create/show/PATCH. Close its runtime, security, and supporting-data gaps before storefront or commerce work.

## Checkpoint 0 — Verified runtime

- Establish an approved schema-ready PostgreSQL development/test path.
- Run Product contract tests against PostgreSQL.
- Decide same-origin BFF/proxy versus direct-browser topology.

Gate: Product POST/GET/PATCH works against the approved schema and browser routing is explicit.

## Checkpoint 1 — Admin authentication

- Execute the existing STEP 03A plan.
- Protect `AdminAPIView`.
- Add frontend login/session bootstrap/current user/logout/guard.

Gate: anonymous Product access fails and auth lifecycle/OpenAPI/E2E agree.

## Checkpoint 2 — Category options and minimal Product Create

- Add the smallest approved category read/options endpoint.
- Implement `/admin/products/new`.
- Map required Product fields plus one active default variant and inventory.
- Map envelopes and 409/422/500 states.
- Explicitly defer unsupported mock fields.

Gate: authenticated PostgreSQL-backed Product creation E2E passes.

## Checkpoint 3 — Product Edit

- Implement `/admin/products/[id]/edit` using existing GET/PATCH.
- Hydrate nested categories/variants/inventory/images.
- Preserve omission/null/clear and stable nested IDs.

Gate: Create → GET → PATCH → reload persistence E2E passes.

## Checkpoint 4 — Product list/search

- Define and implement collection GET with search/filter/sort/pagination.
- Implement `/admin/products` table with loading/error/empty/page state.

Gate: created Products are deterministically discoverable and navigable.

## Checkpoint 5 — Media upload

- Choose storage ownership and implement upload, validation, durable URLs, authorization, and cleanup.
- Integrate progress/error/retry, order, primary, alt, and variant metadata.

Gate: uploaded files survive reload and metadata changes without orphans.

## Checkpoint 6 — Public storefront

- Add active/published Product list/by-slug and Category APIs.
- Define display price, availability, featured, and resolved-image projection.
- Replace static product/category imports route by route.

Gate: an admin-published Product appears in storefront list/detail/category/search.

## Checkpoint 7 — Projects and content

Only after explicit approval, add public Project and Blog APIs and replace static arrays.

## Deferred commerce decision

Do not build customer/cart/order/payment/shipping merely to mirror the localStorage prototype. Approve product/domain scope first.

## Top 10 next actions

1. Establish a schema-ready PostgreSQL development/test path.
2. Decide browser integration topology and environment contract.
3. Execute STEP 03A admin authentication.
4. Add frontend admin auth bootstrap and guards.
5. Add a minimal category-options API.
6. Freeze and test the Product form DTO/mapping.
7. Implement authenticated minimal Product Create.
8. Implement Product GET hydration and PATCH Edit.
9. Add admin Product list/search/filter/pagination and table UI.
10. Implement the media upload/storage vertical slice.

## Recommended next vertical slice

After PostgreSQL and authentication prerequisites:

```text
Category options + authenticated minimal Product Create
→ one active default variant and inventory
→ Django POST contract/envelope/error mapping
→ returned Product confirmation
→ PostgreSQL-backed Playwright E2E
```

Do not include upload, multiple variants, storefront publication, or commerce in the first slice unless separately approved.
