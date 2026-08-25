# Prioritized gap list

Severity reflects current admin Product/storefront integration, not speculative commerce scope.

## BLOCKER

1. Admin Product endpoints are anonymous `AllowAny`.
2. No real Product Create/Edit frontend exists.
3. No frontend HTTP/client/BFF/base-URL boundary exists.
4. No category discovery API exists.
5. Fresh Django Compose cannot provide the unmanaged Product schema.
6. Product mock fields do not satisfy STEP 02A.

## HIGH

1. No Product collection/list/search/filter/sort/pagination API or admin table.
2. No public storefront Product/Category APIs.
3. No upload/storage/media URL lifecycle.
4. No storefront display-price/image/availability/by-slug DTO.
5. No real PostgreSQL Product validation.
6. No cross-repository contract or E2E test.

## MEDIUM

1. Projects and Blog models are disconnected from static pages.
2. PATCH omission/null/clear/non-deletion semantics lack UI design.
3. Admin loading/error/retry/conflict/unsaved-change states are absent.
4. Pricing terminology does not align.
5. Per-dimension customization cannot persist.
6. Image alt/order/variant association lacks UI.
7. Same-origin architecture is documented but not implemented.
8. Readiness does not verify required application schema.

## LOW

1. Admin Products active state is hardcoded.
2. Quick-add/search/notifications are decorative.
3. Remote-data loading polish remains deferred.
4. Ratings/reviews/best-seller semantics have no backend source.
5. Brand, weight, tax, shipping, and discount percentage need explicit decisions.

## Speculative/deferred commerce

Cart, customer login, checkout, orders, payment, and shipping are browser-only prototypes. Backend implementation is not automatically recommended until their scope is approved.
