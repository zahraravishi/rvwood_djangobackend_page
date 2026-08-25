# Frontend inventory

## Technology and configuration

- Next.js 16.3 App Router, React 19.2, TypeScript 6, Tailwind 4.
- No axios dependency and no `fetch` call.
- No frontend `.env.example` or backend-base environment variable.
- `next.config.ts` contains only `agentRules: false`; no rewrites, proxy, image remote patterns, or CORS-related integration.
- Root layout is Persian/RTL and uses Google-hosted Vazirmatn through `next/font/google`.

## Routes and data sources

| Route | Implemented UI | Data source | Integration state |
|---|---:|---|---|
| `/` | Yes | Static hero/assets, categories, products, projects, benefits | FRONTEND ONLY |
| `/shop` | Yes | `src/data/products.ts`; client-only filter/sort | FRONTEND ONLY |
| `/product/[slug]` | Yes | Static product lookup and static params | FRONTEND ONLY |
| `/category/[slug]` | Yes | Static category/product arrays | FRONTEND ONLY |
| `/search?q=` | Yes | In-memory normalized substring search | FRONTEND ONLY |
| `/projects`, `/projects/[slug]` | Yes | `src/data/projects.ts` | FRONTEND ONLY |
| `/blog`, `/blog/[slug]` | Yes | `src/data/blog.ts` | FRONTEND ONLY |
| `/cart` | Yes | ShopProvider + `localStorage`; seeded with two products | FRONTEND ONLY / MOCK |
| `/favorites` | Yes | ShopProvider + `localStorage` | FRONTEND ONLY / MOCK |
| `/login` | Yes | Hardcoded OTP `12345`; localStorage user | FRONTEND ONLY / MOCK |
| `/account` | Yes | localStorage profile/orders; client redirect guard | FRONTEND ONLY / MOCK |
| `/checkout` | Yes | localStorage user/cart; creates local mock order | FRONTEND ONLY / MOCK |
| `/checkout/success` | Yes | Order ID query string only | FRONTEND ONLY / MOCK |
| `/contact` | Yes | Form writes browser localStorage | FRONTEND ONLY / MOCK |
| `/about`, `/faq` | Yes | Inline static content | Static |
| `/admin` | Shell/dashboard heading only | Hardcoded labels | FRONTEND ONLY |
| `/admin/products` and all other sidebar destinations | No page files | Link only | BROKEN / Next.js 404 |

## Storefront product capability

The frontend `Product` type is a presentation model:

```text
id:number, slug, title, price:number, rating, reviews,
image, category?, categorySlug, description, specifications: Record<string,string>
```

It has no variants, inventory, publication state, featured flag, price mode/unit, compare-at price, primary image collection, or availability model. Product cards always allow add-to-cart; product detail always shows a single image and single price. There is no stock check or loading/error state for catalog data because catalog data is synchronous and static.

## Filters, search, sorting, pagination

- Shop category filter is a hardcoded `<select>` with four slugs.
- Sorting is local by price, rating, or review count; “popular” means descending review count.
- Search normalizes Arabic `ي/ك` and performs a local substring check over title/category/description.
- Category pages filter the static array; `best-sellers` sorts by reviews.
- There is no pagination UI or state.
- There is no remote loading, retry, or API error handling.

## Admin capability

The implemented admin app consists of:

- responsive layout/sidebar/topbar;
- static global search input with no handler;
- static “quick add,” notifications, admin name, and role;
- a dashboard heading at `/admin`.

The sidebar has 12 destination links, but only `/admin` has a page. “Products” is hardcoded active regardless of route. There is no admin guard, login, current-user request, list/table, create/edit/detail form, API client, loading state, error state, or save behavior in the Next.js application.

## Product Create design reference (not application code)

`design-reference/admin/rvwood_admin_create_product/` is a directly opened HTML/CSS/JS mock. Its README explicitly says save/publish are mock interactions and no backend/API is connected. It contains intended fields for basic information, images, dimensions/features, pricing, inventory, publication, and customization. JavaScript only:

- mirrors title/price/stock into preview;
- creates an in-memory blob URL for one selected image;
- toggles visual controls;
- displays success toasts without persistence.

There is no Product Edit reference and this mock is not reachable from a Next.js route.

## Authentication and browser storage

- Customer login accepts any valid-looking Iranian mobile plus constant OTP `12345`.
- The “user” is a plain object in localStorage; no cookie/token/session exists.
- `/account` and `/checkout` use client-side redirect effects only.
- `/admin` is completely unguarded and is unrelated to the storefront mock customer.
- Logout only clears the local user object.

## Commerce UI (approved only as existing frontend scope)

- Cart supports add, quantity, removal, clear, totals, and begins seeded with products 1 and 2.
- Checkout collects full name, phone, province, city, postal code, and address.
- Order placement creates a browser-only ID and status `ثبت شده`, empties the local cart, and stores the order.
- Shipping is hardcoded free; payment is explicitly not real.
- There is no Django cart, customer, address, order, payment, or shipping capability.

These are existing UI flows, not a basis to claim approved backend implementation scope.

## Media UI

The production storefront uses committed files under `public/images`. The standalone Product Create mock supports one file selection/drop and object-URL preview, but no upload, multi-file persistence, MIME/size enforcement beyond the file input accept hint, ordering interaction, primary selection interaction, or variant association.

## Frontend tests

- Vitest: one utility suite with four assertions around cart total, Persian normalization, mobile validation, and formatting.
- Playwright: four mock/static scenarios (search/navigation, seeded cart quantity, mock OTP, guest checkout redirect).
- No component tests, admin tests, API client tests, contract tests, network error tests, or cross-repository E2E tests.
