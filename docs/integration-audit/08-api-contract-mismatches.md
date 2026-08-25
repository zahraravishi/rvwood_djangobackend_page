# API contract mismatches

## Summary

No frontend HTTP expectation is encoded as a client function, request type, URL, or environment variable. Comparisons therefore use frontend presentation/state models and the standalone mock against Django’s current API.

| Area | Classification | Evidence |
|---|---|---|
| API base URL/client | NOT IMPLEMENTED | No env/client/proxy |
| Admin Product create | PARTIAL MATCH | POST exists; mock only |
| Admin Product edit | BACKEND ONLY | GET/PATCH exist; no UI |
| Admin Product list/search | NOT IMPLEMENTED | No UI or GET collection |
| Categories | BACKEND ONLY model | IDs required; no read API |
| Storefront Products | MISMATCH | Static flat model; no public API |
| Image metadata | PARTIAL MATCH | Django metadata versus local/blob URLs |
| File upload | NOT IMPLEMENTED | No backend transport/storage |
| Admin authentication | NOT IMPLEMENTED | Static label and anonymous API |
| Commerce | FRONTEND ONLY | Browser storage only |
| Projects/blog | DISCONNECTED | Static UI plus backend models, no APIs |

## URL/method mismatches

- Django create is `POST /api/v1/admin/products`; nothing calls it.
- Django detail/edit is `GET/PATCH /api/v1/admin/products/{numeric_id}`; storefront uses static `/product/{slug}`.
- Collection GET, category, storefront, auth, upload, project, blog, inventory, cart, and order endpoints do not exist.

## Product shape mismatches

| Frontend | Django | Classification |
|---|---|---|
| `title` | `name` | MISMATCH |
| single `price` | `variants[].price` plus pricing mode | MISMATCH |
| `rating`, `reviews` | absent | FRONTEND ONLY |
| single image URL | image metadata array | MISMATCH |
| category label/slug | category objects / numeric IDs | MISMATCH |
| flat specifications | technical JSON plus variant fields | PARTIAL MATCH |
| no variants | required aggregate | BACKEND ONLY |
| no availability | nested inventory | BACKEND ONLY |

## Type, response, and auth mismatches

- Frontend IDs are local constants unrelated to DB IDs.
- Django prices are integer Toman; dimensions serialize as decimal strings.
- Django enums use English tokens; mock UI uses Persian labels.
- Django create requires explicit booleans that frontend does not collect.
- Django success is wrapped in `data/meta`; errors use normalized codes and flattened fields.
- Django provides no display price, media URL, availability, rating, or review count.
- Product endpoints require no credentials today, which blocks secure integration.
- Architecture assumes same-origin Next.js/BFF, but frontend implements no BFF/rewrite.

## Decisions required

1. Browser/BFF topology.
2. Admin credential/CSRF contract.
3. Product form DTO and mapping.
4. Category options endpoint.
5. Product list query/pagination contract.
6. Public storefront projection.
7. Upload/storage/media URL contract.
8. Whether ratings/reviews/best-seller behavior remains static or becomes approved scope.
