# Current system map

## Repository boundaries

```text
Next.js 16 frontend (port 3000 when run)
├── Storefront App Router pages
│   ├── static TypeScript arrays: products, categories, projects, blog
│   └── localStorage: mock user, cart, favorites, mock orders
├── Admin shell at /admin
│   └── links to unimplemented admin routes
└── Standalone create-product HTML design reference
    └── object-URL image preview + toast-only save/publish

No HTTP connection

Django 5.2 / DRF backend (port 8001 when run)
├── health/readiness API
├── Product aggregate create/show/PATCH API
├── unmanaged catalog/inventory/project/content models
├── PostgreSQL expected to contain the historical approved schema
└── Redis or local-memory cache used by readiness
```

## Actual connection state

There is no end-to-end frontend → client function → HTTP request → Django URL path. Repository-wide frontend searches found no `fetch`, axios dependency/usage, API route, backend base URL, or public environment variable. Consequently:

- no existing connection is fully functional;
- no Django endpoint is consumed by the frontend;
- backend Product Create/Show/PATCH is **BACKEND ONLY / NOT INTEGRATED**;
- all storefront and commerce behaviors are **FRONTEND ONLY** relative to Django;
- admin sidebar links that imply product/category/inventory capabilities lead to routes that do not exist in the Next.js app.

## Django request path that exists independently

```text
POST /api/v1/admin/products
→ rvwood.urls
→ apps.catalog.api.urls.ProductCollectionView
→ StoreProductSerializer
→ ProductAggregateValidator
→ ProductWriter.create (atomic)
→ Product / CategoryProduct / ProductVariant / Inventory / ProductImage
→ get_product_for_edit selector
→ ProductDetailSerializer
→ {data, meta.request_id}
```

```text
GET or PATCH /api/v1/admin/products/{id}
→ rvwood.urls
→ ProductDetailView
→ get_product_for_edit
→ [PATCH only: UpdateProductSerializer → validator → ProductWriter.update]
→ ProductDetailSerializer
→ {data, meta.request_id}
```

These backend paths are implemented and SQLite API-tested, but are not securely exposed because `AdminAPIView` disables authentication and uses `AllowAny`. They also require an already schema-ready database in local/production mode.

## Data ownership map

| Concern | Current source of truth |
|---|---|
| Storefront products | `frontend/src/data/products.ts` (6 static records) |
| Storefront categories | `frontend/src/data/categories.ts` (6 static records; “best sellers” is synthetic) |
| Projects | `frontend/src/data/projects.ts` (5 static records) |
| Blog | `frontend/src/data/blog.ts` (3 static records) |
| Cart/favorites/customer/orders | Browser `localStorage`, key `rvwood-store-v1` |
| Contact submissions | Browser `localStorage`, key `rvwood-contact-messages` |
| Newsletter | Browser `localStorage`, key `rvwood-newsletter` |
| Admin identity label | Hardcoded `مدیر سیستم` / `مدیر کل` |
| Django Product aggregate | Existing PostgreSQL tables in local/production; managed SQLite tables in tests |
| Product image files | No Django ownership; only metadata paths are modeled |

## Complete product-flow blockers

1. No shared frontend HTTP/client layer or base URL/topology.
2. No implemented Next.js admin Product Create/Edit/List/Detail routes.
3. No backend authentication; write endpoints are public.
4. No backend category read API, so create/edit cannot populate `category_ids` from Django.
5. No backend product list/search/filter/pagination API.
6. No public storefront Product/Category API.
7. Product mock and STEP 02A field contracts differ materially.
8. File selection exists only in the static mock; Django persists paths but cannot upload files.
9. Unmanaged models require a pre-existing approved PostgreSQL schema; fresh Compose is insufficient.
10. No cross-repository contract or E2E test exists.
