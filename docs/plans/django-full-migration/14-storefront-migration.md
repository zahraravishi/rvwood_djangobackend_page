# Storefront and commerce migration

Status: PLANNED

## Public read APIs

Implement public, read-only Django projections independently from admin write aggregates:

| API | Required behavior |
|---|---|
| `GET /api/v1/categories` and `/{slug}` | active navigation, image, counts/order as approved |
| `GET /api/v1/products` and `/{slug}` | published/active only, list/detail projection, page metadata |
| `GET /api/v1/search` | normalized Persian query, bounded term, deterministic results |
| `GET /api/v1/projects` and `/{slug}` | published portfolio and resolved media |
| `GET /api/v1/posts` and `/{slug}` | published content, pagination, sanitized body |

Product list supports approved category, price, availability, featured, fulfillment, search, and sorting filters. Query semantics, null handling, maximum page size, and stable tie-breaker must be OpenAPI-defined. Cache only public representations with versioned keys and explicit invalidation after commits.

## Visibility and availability

A public Product must satisfy the approved combination of active, published status, and publication time. Public variants are active only. Availability is derived server-side from fulfillment type, inventory tracking, quantity minus reserved quantity, and backorder policy; the browser does not infer sale eligibility from static stock text.

## Required commerce scope: new Django work

Laravel routes do not implement commerce, so these are not parity ports:

- customer profile and addresses;
- guest/authenticated cart and favorites, including login merge;
- authoritative repricing and availability validation;
- orders with immutable line/address/price snapshots;
- inventory reservation/movement model and expiry;
- checkout state machine;
- payment initiation, callback verification, reconciliation, retry/idempotency;
- contact and newsletter submissions;
- Background delivery/reconciliation/cleanup jobs where a concrete requirement justifies a worker or scheduler.

## Commerce sequencing

1. Customer identity/profile/address.
2. Server catalog pricing/availability.
3. Guest cart token plus authenticated cart/favorites and deterministic merge.
4. Order schema/state machine and inventory reservation transaction.
5. Checkout confirmation/idempotency.
6. Payment-provider sandbox integration, signed callback, server verification, reconciliation.
7. Engagement submissions and operational notifications.

The server recalculates totals; no frontend price, shipping label, discount, or payment result is authoritative. Money remains integer Toman unless an explicit contract migration is approved.

## Scope classification

| Capability | Priority |
|---|---|
| Public catalog/projects/blog | P1 required |
| Customer OTP/profile/address | P1 required |
| Cart/favorites/orders/checkout/payment/basic shipping rule | P1 required final scope |
| Contact/newsletter | P1 required final scope |
| Discounts, customer-written reviews, taxes, carrier integration, refunds/returns, custom quotes, reports/settings | P2; implement only with approved requirements |

Current frontend rating/review numbers may become read-only migrated aggregate values. They do not approve a review-writing system.

## Gates

Public APIs require query/visibility/cache/PostgreSQL tests and real-data E2E. Commerce requires state-transition, ownership, idempotency, concurrency/oversell, callback authenticity, reconciliation, failure recovery, and audit tests. Payment cannot cut over until a real provider and operational reconciliation are approved.
