# Frontend inventory

Status: PLANNED

## Transport finding

The Next.js frontend has no `fetch`, Axios client, backend base URL, API route/BFF, or real backend environment contract. It does not depend on Laravel at runtime; it is completely disconnected from both backends.

## Backend-dependent features

| Area | UI exists | Current source | Required target |
|---|---:|---|---|
| Homepage products/categories/projects | Yes | `src/data/*.ts` | Django public APIs |
| Shop/category/search | Yes | Static products/categories and client filtering | Django catalog/search APIs |
| Product detail | Yes | Static Product array and static image paths | Django product-by-slug API |
| Projects/blog | Yes | Static arrays | Django public project/post APIs |
| Login/account | Yes | Hardcoded OTP `12345`, mock user/local state | Django customer OTP/session APIs |
| Cart/favorites | Yes | `ShopProvider` localStorage | Django APIs with guest merge |
| Checkout/orders/customer details | UI/mock behavior present | local state/mock data | Django commerce APIs |
| Contact/newsletter | Yes | localStorage | Django engagement APIs |
| Admin shell/dashboard | Yes | Static shell | Protected Django-backed admin |
| Admin Product routes/forms | No usable Next.js route | Sidebar links/design reference only | Build against Django APIs |
| Categories/inventory/media admin | Navigation only | Not implemented | Build after backend capability |

## Static/mock locations and removal conditions

| Location | Consumers | Replacement | Remove only when |
|---|---|---|---|
| `src/data/products.ts` | home/shop/category/product/search/cart/favorites | public catalog plus cart APIs | list/detail/search/cart E2E passes on PostgreSQL |
| `src/data/categories.ts` | home/category filters/routes | public categories API | routes and empty/404 states pass |
| `src/data/projects.ts` | home/projects | public projects API | list/detail/media rendering passes |
| `src/data/blog.ts` | blog list/detail | public posts API | list/detail/404 passes |
| `ShopProvider` storage | login identity/cart/favorites | session/cart/favorites APIs | guest/auth merge and reload tests pass |
| `LoginForm` code 12345 | login | OTP request/verify | delivery, expiry, throttle, CSRF E2E passes |
| contact/newsletter localStorage | forms | Django submission APIs | success/error/idempotency behavior passes |

## Admin state

The `/admin` shell exists, but sidebar links such as `/admin/products` and `/admin/categories` do not have implemented pages. The standalone Product Create design is not a Next.js integration and does not construct a STEP 02A payload. There is no Product edit flow.

## Frontend contract gaps

- Static Product uses one price/image/category and rating/review fields; Django returns nested variants/images/categories and no rating/review aggregates.
- Static IDs/slugs are frontend fixtures and do not prove correspondence with PostgreSQL rows.
- Search and sorting are in-memory. Backend query vocabulary/pagination does not exist.
- Cart totals use static price and are not authoritative.
- No standardized 401/403/404/409/422/429/500/network handling.
- No CSRF bootstrap/header or same-origin BFF boundary.

## Test coverage

Vitest has four utility assertions. Playwright has four mock/static scenarios, including hardcoded OTP. There are no frontend component API tests, contract tests, real backend tests, or real-data E2E scenarios.

## Cutover rule

Static or localStorage business data is removed one consumer at a time only after its Django API, contract test, loading/error/empty states, PostgreSQL-backed E2E, and rollback path pass.
