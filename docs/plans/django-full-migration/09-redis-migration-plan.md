# Redis migration plan

Status: PLANNED

## Current inventory

| Responsibility | Laravel | Django | Decision |
|---|---|---|---|
| Readiness/cache ping | Active | Active | MIGRATE to Django only |
| Application cache | Configured; no business keys found | Cache backend configured | REDESIGN with owned namespace |
| Sessions | Config/table capability; no routed auth | Missing | Django cached DB sessions |
| Throttling/OTP state | Not implemented | Missing | Django coordination namespace plus durable audit |
| Queue broker | Worker/config, no application jobs | Missing | RETIRE Laravel queue; no baseline replacement |
| Background-task state | Laravel failed-job tables only | None | Design only with the first concrete async requirement |

## Target separation

Use separate logical Redis DBs or equivalent isolated endpoints and explicit prefixes:

| Use | Suggested DB | Prefix | Durability |
|---|---:|---|---|
| Cache | 1 | `rvwood:cache:v1:` | Disposable |
| Cached DB sessions | 2 | `rvwood:session:v1:` | PostgreSQL session row authoritative |
| Future background broker, if approved | 3 | Reserve a tool-specific versioned prefix | Configure only with the selected later runtime; jobs must be idempotent |
| OTP/throttle/locks | 4 | `rvwood:coordination:v1:` | Ephemeral counters; durable outcomes/audit in PostgreSQL |

Production may use separate Redis instances instead of DB numbers; isolation semantics must remain.

## Migration rules

- Django never reads Laravel cache/session/queue keys.
- Do not `FLUSHDB` or delete broad keyspaces.
- Inventory Laravel key prefixes and queue depths before cutover.
- Stop enqueueing Laravel work, drain or explicitly classify remaining messages, then stop its worker.
- Session cutover invalidates Laravel sessions by design; communicate/re-authenticate rather than translating opaque session state.
- Cache loss must degrade performance, not corrupt durable state.
- Locks require bounded TTL, owner token, safe release, and a PostgreSQL invariant/idempotency backstop.

## Deferred background-runtime decision

MIG-02 does not install or require Celery, a worker, or a scheduler. Introduce a background runtime only when an approved slice proves a concrete need such as media cleanup, OTP delivery, notifications, payment reconciliation, or scheduled jobs. At that point, compare the smallest viable choices, record the operational owner and Redis namespace, and add only the worker/scheduler actually required.

Regardless of tool choice, do not move core transactional writes into background work. Dispatch after transaction commit, make work idempotent, and keep durable business truth in PostgreSQL.

## Validation gates

- Real Redis connectivity/readiness and outage/recovery tests.
- Session persistence, logout/revocation, expiry, and cache-loss tests.
- OTP rate-limit atomicity and expiry tests.
- If a background runtime is introduced: broker redelivery, worker crash, duplicate job, poison job, and graceful drain tests.
- Prefix/DB isolation checks proving Django ignores Laravel state.
- Metrics/logs for connection errors, queue depth/age, retries, failures, and task/request correlation.
