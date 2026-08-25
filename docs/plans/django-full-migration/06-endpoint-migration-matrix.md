# Endpoint migration matrix

Status: PLANNED

## Existing endpoints

| Method | Laravel endpoint | Django endpoint | Contract | DB behavior | Frontend usage | Tests | Cutover |
|---|---|---|---|---|---|---|---|
| GET | `/` | None | N/A | None | None | Laravel platform | Retire informational route |
| GET | `/up` | `/up` | MATCH | None | None | Both platform suites | Not routed/observed |
| GET | `/ready` | `/ready` | PARTIAL | Both probe PG/Redis; dependency naming/config checks differ | None | Mock/service-level | Requires real runtime proof |
| GET | `/api/v1/ping` | same | PARTIAL | None | None | Both platform suites | Django accepts `*/*`; approved relaxation |
| POST | `/api/v1/admin/products` | same | PARTIAL MATCH | Both atomic nested writes; exact PG equivalence unproven | None | Strong SQLite/Laravel tests | BLOCKED by auth/PG/UI |
| GET | `/api/v1/admin/products/{product}` | same | PARTIAL MATCH | Same aggregate tables/query graph | None | Both suites | BLOCKED by auth/PG/UI |
| PATCH | `/api/v1/admin/products/{product}` | same | PARTIAL MATCH | Django adds explicit row locking; concurrency parity unproven | None | Both suites; Django SQLite | BLOCKED by auth/PG/UI |

## Existing contract decisions

- Preserve `data`/`error` envelopes and `meta.request_id`.
- Preserve 201 create, 200 reads/updates, 404 missing, 409 conflicts, and 422 validation.
- Django's 415 for non-JSON bodies and normal DRF Accept negotiation are authoritative.
- Do not reproduce Laravel's 406 response for clients sending `Accept: */*`.
- Add authentication to admin operations as an explicit security migration; anonymous access is not a compatibility promise.
- No existing endpoint performs file upload, Redis mutation beyond readiness, queue dispatch, or authentication side effects.

## Planned target endpoints

These are proposed contracts and must be finalized in OpenAPI before implementation.

| Area | Method/path | Purpose | Origin |
|---|---|---|---|
| Admin auth | `POST /api/v1/admin/auth/login` | Email/password session login | DJANGO ONLY |
| Admin auth | `POST /api/v1/admin/auth/logout` | Revoke current session | DJANGO ONLY |
| Admin auth | `GET /api/v1/admin/auth/me` | MIG-03A current identity/active/staff state; MIG-03B may add effective permissions | DJANGO ONLY |
| Admin catalog | `GET /api/v1/admin/products` | List/search/filter/sort/page | DJANGO ONLY |
| Admin categories | `/api/v1/admin/categories[...]` | Selection and management | DJANGO ONLY |
| Admin media | `POST /api/v1/admin/media/images` | Validated binary upload | DJANGO ONLY |
| Public categories | `GET /api/v1/categories`, `/{slug}` | Published navigation | DJANGO ONLY |
| Public products | `GET /api/v1/products`, `/{slug}` | Published catalog/detail | DJANGO ONLY |
| Public search | `GET /api/v1/search` | Search contract | DJANGO ONLY |
| Public projects | `GET /api/v1/projects`, `/{slug}` | Portfolio | DJANGO ONLY |
| Public posts | `GET /api/v1/posts`, `/{slug}` | Blog/content | DJANGO ONLY |
| Customer auth | `POST /api/v1/auth/otp/request`, `/verify`, `/logout` | Mobile OTP session lifecycle | DJANGO ONLY |
| Customer account | `GET/PATCH /api/v1/me`; `/api/v1/me/addresses[...]` | Profile/address ownership | DJANGO ONLY |
| Cart/favorites | `/api/v1/cart[...]`, `/api/v1/favorites[...]` | Guest/customer durable state | DJANGO ONLY |
| Checkout/orders | `/api/v1/checkout[...]`, `/api/v1/orders[...]` | Authoritative purchase state | DJANGO ONLY |
| Payments | `/api/v1/payments[...]`, provider callback | Initiate/verify/reconcile | DJANGO ONLY |
| Engagement | `POST /api/v1/contact`, `/api/v1/newsletter/subscriptions` | Replace localStorage submissions | DJANGO ONLY |

## Contract requirements for every planned endpoint

Document method/path, auth/CSRF, request schema, response schema, status codes, field errors, idempotency, transaction boundaries, database writes, Redis keys, asynchronous side effects, rate limits, ownership, and request ID. A matching path or HTTP 200 is not parity.

List endpoints use:

```json
{
  "data": [],
  "meta": {
    "request_id": "...",
    "pagination": {"page": 1, "page_size": 24, "total": 0, "pages": 0}
  }
}
```

Query enums and defaults must be explicit in OpenAPI; unknown filters must not be silently normalized.
