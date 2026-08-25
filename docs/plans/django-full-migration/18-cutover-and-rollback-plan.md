# Cutover, observability, and rollback

Status: PLANNED

## Endpoint lifecycle

```text
Laravel active -> Django implemented -> contract parity proven
-> PostgreSQL behavior proven -> frontend/integration E2E passes
-> route slice to Django -> observe -> retire Laravel endpoint
```

No dual writes. Routing is by coherent endpoint slice; all methods that mutate one aggregate move together when mixing would make behavior ambiguous.

## Pre-cutover checklist

- Accepted OpenAPI contract and intentional-difference register.
- Backup/restore and before-cutover fingerprint.
- Django migrations/schema state at approved level.
- PostgreSQL/Redis/provider/object-store tests passed.
- Auth/RBAC applied where required.
- Frontend/BFF source selection explicit and reversible.
- Dashboards/queries and on-call owner ready.
- Abort thresholds, rollback command/change, and validation query rehearsed.

## Minimum observability

Use structured logs with request ID, route, method, status, latency, authenticated actor ID where safe, release, and sanitized error code. Capture 4xx/5xx rates, latency percentiles, database connection/query/lock errors, Redis errors, media/provider errors, and business outcomes such as Product writes/order/payment transitions. If a background runtime is later introduced, also capture queue depth/age, retries, and failures. Do not log passwords, sessions, OTPs, payment secrets, or full sensitive payloads.

This is deliberately a small operational baseline, not a new observability platform.

## Rollback before Django-only state

For health/Product parity slices, stop new traffic, wait for in-flight requests, route the entire slice to Laravel, verify Laravel health and database invariants, compare error/write metrics, and retain Django logs/fingerprint for diagnosis. Do not automatically retry an ambiguous failed write against the other backend; clients use idempotency/conflict reconciliation.

## Rollback after Django-only state

Once Django creates identity, media, cart, order, or payment state Laravel cannot interpret, Laravel is not a valid write fallback. Roll back to the previous compatible Django image/database state or forward-fix. Never send paid orders, inventory reservations, or provider callbacks to Laravel or browser localStorage.

## Observation and retirement

Define per-slice minimum volume/time based on actual traffic; low-traffic slices require synthetic canaries/manual transactions. Compare error/latency/business invariants and investigate all unexpected 409/422/5xx changes. Only after acceptance is the corresponding Laravel route disabled and documented retired. Keep source/archive and protected backup through the global rollback window.

## Emergency principles

Protect data before availability, stop a harmful writer, preserve evidence, use named incident authority for restore/failback, and reconcile any request with unknown outcome before replay.
