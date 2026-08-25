# Frontend real-data cutover

Status: PLANNED

## Transport standard

Create one typed server-side transport behind same-origin Next.js BFF routes. Server-only environment variables define the Django origin; no browser bundle receives internal credentials or an unrestricted backend URL. Centralize timeouts, JSON/multipart handling, request IDs, cookie/CSRF forwarding, envelope parsing, and error mapping.

Do not add page-local `fetch` wrappers. The BFF is not a second business-logic layer: Django owns validation, authorization, pricing, inventory, and state transitions.

## Error contract

| Condition | Frontend behavior |
|---|---|
| 401 | Clear stale auth view and redirect/prompt with safe return URL |
| 403 | Render forbidden state; do not present as logged out |
| 404 | Route-level not found or item removed |
| 409 | Preserve form/cart state and show conflict/reload action |
| 422 | Map exact field paths, including nested arrays |
| 429 | Respect retry guidance and show bounded retry state |
| 500 | Generic recoverable error with request ID |
| Timeout/network | Retry only safe/idempotent operations; clear offline state |

## Slice lifecycle

```text
Mock/static source -> Django API + OpenAPI -> typed BFF client -> page integration
-> loading/error/empty states -> PostgreSQL-backed E2E -> observe -> remove mock
```

Never remove a fallback fixture before the real-data E2E gate. Do not retain a silent production fallback to stale mock business data; during rollout, choose the source explicitly by route/feature flag.

## Cutover inventory

| Dataset/state | Current consumer | Django replacement | Frontend work | Removal condition |
|---|---|---|---|---|
| products/categories | home/shop/category/search/detail | public catalog/search | async pages, query URL state, DTO mapping | list/detail/search E2E |
| projects/blog | list/detail/home | public projects/posts | async list/detail/404 | published visibility E2E |
| rating/reviews fixtures | cards/detail/sorts | read-only Product aggregates | render nullable/zero values | sort/display contract passes |
| mock login/user | login/account/header | OTP/session/me | CSRF/session provider/guards | login/logout/reload E2E |
| local cart/favorites | provider/cart/favorites | cart/favorites APIs | guest ID, merge, server totals | anonymous/auth merge E2E |
| mock checkout/orders | checkout/account | checkout/orders/payments | state-driven screens/idempotency | sandbox payment E2E |
| contact/newsletter storage | forms | submission APIs | pending/success/error/429 | API/E2E and abuse controls |
| admin static shell | admin routes | admin auth/catalog/media | protected layouts and CRUD pages | RBAC Product E2E |

## Cutover order

Admin auth/Product proves write integration first. Public catalog/content follows and replaces static discovery. Customer auth precedes persistent cart/favorites. Checkout/orders/payment follows only after server pricing/availability and inventory concurrency are proven.

## Frontend quality gates

- Accessible pending, empty, validation, forbidden, conflict, failure, and retry states.
- No hydration mismatch from localStorage/session handoff.
- URL-backed filters and deterministic pagination.
- No Laravel hostname or contract import in source/build/runtime environment.
- Request ID visible in support-facing failures.
- Contract tests detect schema drift; Playwright runs against real Django/PostgreSQL/Redis where applicable.
