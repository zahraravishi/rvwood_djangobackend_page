# Frontend ↔ backend integration matrix

## Admin

| Feature | Frontend exists | Backend exists | API exists | Connected | Contract match | Current state | Missing work |
|---|---:|---:|---:|---:|---|---|---|
| Admin shell | Yes | N/A | N/A | No | FRONTEND ONLY | Layout at `/admin` | Keep shell; add real pages/guards after auth |
| Admin authentication | No | No | No | No | NOT IMPLEMENTED | Static admin identity only; auth plan docs exist | Implement approved STEP 03A, then frontend admin auth |
| Current admin user | Hardcoded label | No user model | No | No | FRONTEND ONLY | `مدیر سیستم` / `مدیر کل` | Auth `me` contract and bound UI |
| Product create | Design mock only | Yes | POST | No | PARTIAL MATCH | Backend aggregate is usable independently | Implement Next page/form/client and mapping |
| Product edit | No | Yes | GET + PATCH | No | BACKEND ONLY | Backend hydrate/PATCH exists | Implement edit route, hydration, dirty/partial mapping |
| Product detail/show | No admin page | Yes | GET by numeric ID | No | BACKEND ONLY | Storefront detail is unrelated static shape | Admin show/edit route and adapter |
| Product list/table | No | Model only | No GET collection | No | NOT IMPLEMENTED | Sidebar link 404 | Backend list contract/API, then table page |
| Product search | Static global input only | Model only | No | No | NOT IMPLEMENTED | Input has no handler | Approved backend search then frontend binding |
| Product filters | No admin UI | Model fields exist | No | No | NOT IMPLEMENTED | — | Define approved filters with list API |
| Product sorting | No admin UI | Sort fields exist | No | No | NOT IMPLEMENTED | — | Define server sort contract and UI |
| Pagination | No | No | No | No | NOT IMPLEMENTED | — | Define list pagination contract and UI |
| Category selection | Mock label select | Category model | No category read API | No | MISMATCH | Backend needs numeric `category_ids` | Category options endpoint and multi-select mapping |
| Category management | Link only | Model | No | No | BACKEND ONLY model | `/admin/categories` 404 | CRUD scope/API/UI if approved |
| Product variants | No usable UI | Yes | Nested Product API | No | BACKEND ONLY | Backend requires at least one | Variant editor/default/active rules |
| Inventory | Mock product-level fields | Yes per variant | Nested Product API | No | PARTIAL MATCH | UI has stock/threshold; lacks variant/tracking model | Variant inventory mapping and validation UI |
| Product images | Mock gallery | Metadata model | Nested Product API | No | PARTIAL MATCH | Static thumbnails/object URL | Metadata editor plus upload lifecycle |
| Image upload | File chooser in mock | No transport/storage | No | No | FRONTEND ONLY | Preview only | Approved upload/storage API and integration |
| Publication status | Mock draft/published | Yes | Nested Product API | No | PARTIAL MATCH | Labels can map; scheduling format differs | Status mapping and ISO timestamp conversion |
| Featured products | No admin control | `is_featured` | Product write field only | No | BACKEND ONLY | Storefront “suggested” is all static products | Control + public query/list behavior |

## Storefront

| Feature | Frontend exists | Backend exists | API exists | Connected | Contract match | Current state | Missing work |
|---|---:|---:|---:|---:|---|---|---|
| Product list | Yes, static | Product model | No public/list API | No | FRONTEND ONLY | Six imported products | Public catalog list API and adapter |
| Product detail | Yes, static slug | Product aggregate | Admin GET by numeric ID only | No | MISMATCH | Static slug page; admin response lacks display projection | Public by-slug detail API and storefront DTO |
| Categories | Yes, static | Category model | No | No | FRONTEND ONLY | Six local categories; synthetic best-sellers | Public category API and taxonomy mapping |
| Search | Yes, local | Product fields | No | No | FRONTEND ONLY | In-memory substring | Public search contract/API/integration |
| Filtering | Yes, local/hardcoded | Fields/relations | No | No | FRONTEND ONLY | Four hardcoded category values | Public list filters and dynamic options |
| Sorting | Yes, local | Product/variant fields | No | No | MISMATCH | Uses rating/reviews absent in backend | Decide supported sort keys and DTO |
| Pagination | No | No | No | No | NOT IMPLEMENTED | All six render at once | Add only when list contract is approved |
| Product images | Yes, one local URL | Metadata paths | No public API/upload | No | MISMATCH | Committed public assets | Resolved URLs, fallback, gallery contract |
| Availability/inventory | No meaningful display | Inventory model | Nested admin read only | No | BACKEND ONLY | Add-to-cart always enabled | Safe public availability projection |
| Featured products | Static section | `is_featured` field | No list API | No | BACKEND ONLY | All products shown | Public featured query and UI integration |
| Projects/portfolio | Yes, static | Models | No | No | FRONTEND ONLY | Five static records | Public projects list/detail if approved |
| Blog/content | Yes, static | BlogPost model | No | No | FRONTEND ONLY | Three static posts | Public blog list/detail if approved |

## Commerce (existing UI only)

| Feature | Frontend exists | Backend exists/API | Connected | Current state | Missing work |
|---|---:|---|---:|---|---|
| Cart | Yes | None | No | Browser-only, seeded cart | Backend requirement is not inferred; decide ownership before implementation |
| Checkout/customer details | Yes | None | No | Browser form/local mock order | Product decision and approved commerce scope required |
| Orders/account history | Yes | None | No | localStorage records | Approved order/customer domain and APIs if this flow is retained |
| Payment | Explicitly mock | None | No | No payment attempt | Speculative/deferred until approved |
| Shipping | Free label only | None | No | No calculation/selection | Speculative/deferred until approved |

## Existing connection traces

There are **no real frontend → Django connections**. Therefore there is no frontend page/component → API client → HTTP method/path chain to mark functional.

The closest-looking paths are incomplete:

```text
Admin sidebar “Products” → /admin/products → no Next.js page → 404 before any API call
Standalone Product Create mock → toast/object URL only → no HTTP request → Django POST is NOT INTEGRATED
Storefront /product/[slug] → static lookup → no HTTP request → Django admin GET uses numeric ID
```
