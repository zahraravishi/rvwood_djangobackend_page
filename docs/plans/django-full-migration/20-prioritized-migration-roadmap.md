# Prioritized migration roadmap

Status: PLANNED

## Priority definition

- **P0:** safety, ownership, authentication, and runtime foundations that block secure migration.
- **P1:** required Django product capability and frontend cutover.
- **P2:** approved later improvements; not a reason to delay core retirement unless made a release requirement.

## Ordered summary

| Order | Migration ID | Scope | Django work | Frontend work | DB work | Laravel retirement impact | Priority |
|---:|---|---|---|---|---|---|---|
| 1 | MIG-01 | Evidence freeze/recovery baseline | Contract/fingerprint tooling design | Dependency scan | Backup/restore/fingerprint | Freezes migrations/features | P0 |
| 2 | MIG-02 | Platform/runtime/transport | Config, BFF contract, Redis/logging | Shared transport skeleton | No business change | Enables observable routing | P0 |
| 3 | MIG-03A | Admin authentication | Custom User, sessions, login/logout/me, CSRF | Auth contract/guard preparation | Additive auth tables | Replaces anonymous admin identity boundary | P0 |
| 4 | MIG-03B | Minimal RBAC/authorization | Native permission assignments and action checks | Permission-aware admin states | Django permission assignments | Secures Product actions without enterprise RBAC | P0 |
| 5 | MIG-04 | Schema ownership adoption | Exact initial migrations | None | Empty bootstrap + clone adoption | Permanently freezes Laravel schema ownership | P0 |
| 6 | MIG-05 | Admin Product vertical slice | Secure list/create/show/PATCH/categories | Real admin list/create/edit | Product parity/concurrency | Retires Product routes | P1 |
| 7 | MIG-06 | Media | Upload/storage/lifecycle; background runtime only if cleanup requires it | Admin upload/preview/order | MediaAsset/adoption | Retires Laravel storage potential | P1 |
| 8 | MIG-07 | Public catalog/content | Product/category/project/post APIs | Replace static datasets | Read/query/index validation | No remaining read need for Laravel | P1 |
| 9 | MIG-08 | Customer identity/account | OTP/profile/address; background delivery decision | Real login/account | Customer/address tables | Django owns all identity | P1 |
| 10 | MIG-09 | Cart/favorites | Guest/auth state and merge | Replace localStorage authority | Cart/favorite tables | New Django-only state begins | P1 |
| 11 | MIG-10 | Orders/checkout/inventory | State machine/reservations/totals | Real checkout/order UI | Order/reservation tables | Laravel can no longer be write fallback | P1 |
| 12 | MIG-11 | Payments/engagement | Provider/reconcile/contact/newsletter; background runtime if required | Payment/forms states | Payment/submission records | Completes approved final feature dependency | P1 |
| 13 | MIG-12 | Final cutover/archive | Remove active Laravel dependencies | Zero-Laravel build/runtime | Final verification; no destructive cleanup | Retires Laravel runtime | P0 closeout |

## MIG-01 — Evidence freeze and recovery baseline

**Goal:** Establish an immutable, restorable source/data/contract baseline.

**Why now:** Every later parity and ownership claim depends on knowing the deployed truth.

**Dependencies:** Access to actual PostgreSQL, Redis, deployment configuration, and deployed Laravel revision.

**Laravel state:** Active reference; freeze features and migrations; tag revision.

**Django state:** No runtime change.

**Frontend state:** Inventory all static/localStorage/Laravel/Django references and built-environment variables.

**Database impact:** Read-only fingerprint plus encrypted dumps and restore rehearsal; no schema writes.

**API impact:** Capture routes/OpenAPI/request-response characterization and intentional differences.

**Redis impact:** Inventory DBs/prefixes/keys/queue depths without deletion.

**Authentication dependency:** Classify real Laravel users/sessions without importing them.

**Required implementation:** Evidence scripts/runbooks only after approval; artifact storage and sign-off.

**Validation gates:** Successful restore, matching counts/checksums, complete route/config inventory.

**Frontend integration:** None; dependency report only.

**QA:** Reproduce selected Laravel Product characterization tests against the snapshot.

**Rollback strategy:** No mutation; discard failed disposable restore.

**Laravel retirement condition:** Freeze is enforced; nothing retires yet.

**Exit criteria:** Signed baseline, restore time, fingerprint, owners, and drift register.

## MIG-02 — Platform, transport, Redis, and observability

**Goal:** Produce a reproducible Django runtime and one frontend transport boundary.

**Why now:** Auth and every cutover require correct configuration, CSRF/proxy behavior, health, logs, and Redis ownership.

**Dependencies:** MIG-01 and approved deployment topology.

**Laravel state:** Remains active; no new queues/features.

**Django state:** Standardize environment, request logs/metrics, Redis namespaces, and release migration-job design. Do not add a background worker or scheduler.

**Frontend state:** Introduce same-origin BFF/client conventions without moving business data yet.

**Database impact:** None beyond later authentication migration planning.

**API impact:** Preserve `/up`, `/ready`, `/api/v1/ping`; define request-ID propagation and error transport.

**Redis impact:** Create isolated Django cache/session/coordination conventions; reserve background-broker design until a later capability requires it. No Laravel keys are consumed.

**Authentication dependency:** Final cookie/CSRF/proxy settings become prerequisites for MIG-03A.

**Required implementation:** Compose runtime baseline for Django/PostgreSQL/Redis, healthchecks, environment schema, structured logs, and BFF client conventions.

**Validation gates:** Empty baseline runtime boot, PostgreSQL/Redis restart and outage tests, and request ID end-to-end.

**Frontend integration:** Ping/readiness diagnostic only; no business mock removal.

**QA:** Compose smoke and failure injection with PostgreSQL/Redis.

**Rollback strategy:** Revert runtime/BFF deployment; no business data changed.

**Laravel retirement condition:** None; platform is ready for isolated routing.

**Exit criteria:** Approved reproducible target runtime and observability baseline.

## MIG-03A — Admin authentication

**Goal:** Make Django the authority for answering who the administrator is.

**Why now:** Anonymous admin Product writes block safe integration.

**Dependencies:** MIG-01–02 and the detailed `STEP-03A-admin-authentication` plan. The custom User decision must be final before auth migrations.

**Laravel state:** Auth scaffolding remains unused/reference only.

**Django state:** Install accounts/auth/session/contenttypes, the project-wide custom User, Django session authentication, admin login/logout/me, password security, CSRF/cookies, initial provisioning, and the minimal active/staff identity gate.

**Frontend state:** Specify and validate the same-origin BFF/session/CSRF contract. Building the first major business UI remains MIG-05.

**Database impact:** Additive Django auth/accounts/session tables; reviewed legacy-user trace/import only.

**API impact:** Add login/logout/me; all admin APIs reject anonymous, inactive, and non-staff identities. Action permission checks are deferred to MIG-03B.

**Redis impact:** Enable cached DB sessions and login throttles in isolated namespace.

**Authentication dependency:** This is the admin identity dependency; customer OTP remains MIG-08.

**Required implementation:** Follow STEP 03A for password policy, session rotation/revocation, cookie/CSRF behavior, provisioning, API/OpenAPI, and anonymous-access protection. Do not implement action-level RBAC here.

**Validation gates:** Login/logout/me, anonymous/inactive/non-staff rejection, session fixation/expiry/revocation, CSRF/cookie, PostgreSQL auth-migration isolation, and real Redis cache-loss behavior.

**Frontend integration:** Contract-level BFF/browser validation; no token/localStorage credentials. Full admin Product integration remains MIG-05.

**QA:** API and browser-contract cookie/proxy/CSRF tests plus security review.

**Rollback strategy:** Route admin back only if Laravel is secured equivalently; otherwise disable admin writes and roll back Django release.

**Laravel retirement condition:** No identity/session translation required; Laravel auth scaffolding marked unused.

**Exit criteria:** No admin endpoint accepts anonymous/non-staff identity, login/logout/me is complete, and an audited initial admin can be provisioned. This does not claim action authorization.

## MIG-03B — Minimal RBAC and authorization

**Goal:** Answer what an authenticated administrator may do through minimal action-level permissions.

**Why now:** Authentication alone prevents anonymous access but does not authorize Product actions safely.

**Dependencies:** MIG-03A; stable authenticated identity and shared admin API boundary.

**Laravel state:** No routed authorization behavior to preserve; Laravel remains parity reference only.

**Django state:** Apply Django Groups/Permissions or equally minimal native permission checks at the admin boundary. Keep identity and permissions independently changeable.

**Frontend state:** Define permission-aware forbidden/disabled states without treating UI visibility as enforcement.

**Database impact:** Use Django permission/group/assignment tables and minimal data migrations; no enterprise role schema.

**API impact:** Add action-level checks for Product view, add, change, and publication. Return normalized 403 for authenticated identities lacking permission.

**Redis impact:** None required; permission truth remains in PostgreSQL. Avoid embedding long-lived authorization claims in sessions.

**Authentication dependency:** MIG-03A supplies identity; MIG-03B must not change login/session mechanics.

**Required implementation:** Minimal permission identifiers, assignments, shared DRF permission integration, and initial Catalog Manager assignment/provisioning procedure. Do not add departments, arbitrary scopes, or enterprise policy engines.

**Validation gates:** Per-action allow/deny matrix, permission change behavior, inactive/non-staff boundary regression, superuser break-glass, normalized 403, and unchanged Product domain behavior.

**Frontend integration:** Permission-aware admin navigation/actions are completed with MIG-05; backend enforcement is authoritative.

**QA:** API permission matrix and security review focused on privilege escalation and missing checks.

**Rollback strategy:** Disable affected admin actions or roll back the permission deployment; never relax back to `AllowAny`.

**Laravel retirement condition:** Django is the sole authorization authority for every migrated admin operation.

**Exit criteria:** Every existing admin Product method has an explicit minimal permission and proven allow/deny behavior.

## MIG-04 — Django schema ownership

**Goal:** Make Django migrations authoritative without recreating or losing existing data.

**Why now:** Feature migrations cannot safely accumulate while Laravel owns the schema.

**Dependencies:** MIG-01; MIG-03A authentication migrations and MIG-03B permission data accounted for; accepted schema model.

**Laravel state:** Migrations permanently frozen; app may still serve rollback traffic.

**Django state:** Exact legacy initial migrations and managed model state prepared.

**Frontend state:** No behavior change.

**Database impact:** Empty bootstrap, clone reconciliation, targeted fake history for exact existing objects, normal additive migrations.

**API impact:** None intended; run regression suite.

**Redis impact:** None.

**Authentication dependency:** Custom User must already be correctly represented in migration graph.

**Required implementation:** Migration files, fingerprint comparison tooling, adoption/recovery runbook.

**Validation gates:** Empty and restored-clone fingerprints equivalent; counts/sequences/constraints/indexes/data checks and restore pass.

**Frontend integration:** Smoke only.

**QA:** PostgreSQL migration forward/rollback, lock measurement, full API tests.

**Rollback strategy:** Before ownership flag/cutover, stop; after additive adoption, run prior Django with compatible schema; restore only by incident decision.

**Laravel retirement condition:** Laravel can never run another migration.

**Exit criteria:** Django can build empty schema and safely adopt the real schema with recorded history.

## MIG-05 — Secure Admin Product vertical slice

**Goal:** Complete Product list/create/show/edit/category selection from browser to PostgreSQL.

```text
Admin Product UI -> Django API -> PostgreSQL -> Next.js integration
-> real-backend E2E -> remove/decommission relevant design mocks
```

**Why now:** It is the deepest existing backend parity slice and validates the architecture.

**Dependencies:** MIG-02, MIG-03A, MIG-03B, and MIG-04.

**Laravel state:** Product routes remain rollback reference until observation completes.

**Django state:** Finalize parity, admin list/query/category APIs, permissions, OpenAPI, PG locks/tests.

**Frontend state:** Build real admin routes/table/create/edit and aggregate mapper from the design reference.

**Database impact:** Compatible indexes/permissions only as proven; no destructive Product rewrite.

**API impact:** Existing POST/GET/PATCH secured; new list/category endpoints; intentional differences documented.

**Redis impact:** Optional read caching only if measured; invalidation after commit.

**Authentication dependency:** Active staff and named catalog permissions required.

**Required implementation:** Nested error mapping, conflict/deletion decisions, publication permission, deterministic pagination.

**Validation gates:** Laravel/Django normalized parity, PostgreSQL/concurrency, API schema, RBAC, browser E2E.

**Frontend integration:** Loading/empty/validation/conflict/unsaved/404 states and request IDs. Remove or decommission relevant mock/design-only Product behaviors only after the real-backend E2E gate passes.

**QA:** Create draft, publish, edit nested graph, duplicate race, permission matrix.

**Rollback strategy:** Route whole Product write slice back before any Django-only Product contract/data is used; reconcile ambiguous requests.

**Laravel retirement condition:** Observation accepted, then disable three Laravel Product routes.

**Exit criteria:** Admin manages real Products entirely through Django.

## MIG-06 — Media upload and storage

**Goal:** Replace path-only/mock file behavior with Django-owned media lifecycle.

**Why now:** Product/public content cannot rely on durable images without it.

**Dependencies:** MIG-02–05, storage/provider decision.

**Laravel state:** Storage remains read-only fallback for legacy bytes during adoption.

**Django state:** MediaAsset, upload API, validation, associations, cleanup lifecycle, and URL resolution. Select a background runtime here only if the approved cleanup behavior concretely requires asynchronous execution.

**Frontend state:** File selection, upload progress/errors, preview, order, primary and variant association.

**Database impact:** Additive asset/reference migrations and non-destructive backfill.

**API impact:** Authenticated multipart upload and metadata association contracts.

**Redis impact:** No binary cache. If asynchronous cleanup is approved, define a dedicated broker namespace together with the selected background runtime.

**Authentication dependency:** Media add/delete permissions.

**Required implementation:** Local/S3 backends, UUID keys, decoded validation, orphan/delete lifecycle.

**Validation gates:** Byte/checksum counts, security tests, local/S3 parity, backup/restore, E2E rendering.

**Frontend integration:** Replace blob-only behavior after persisted asset E2E.

**QA:** Invalid/oversize/duplicate/interrupted upload, replace/delete retry, authorization.

**Rollback strategy:** Preserve old path and bytes; repoint to verified prior asset, never delete during rollback window.

**Laravel retirement condition:** No referenced media needs Laravel filesystem/config.

**Exit criteria:** Django owns upload, metadata, resolution, and cleanup.

## MIG-07 — Public catalog, projects, and content

**Goal:** Replace storefront static discovery/detail data with published Django reads.

**Why now:** Catalog/admin/media foundations now support accurate public projections.

**Dependencies:** MIG-04–06.

**Laravel state:** No equivalent routes; no parity fallback needed.

**Django state:** Categories/products/search/projects/posts selectors/APIs, visibility, availability, caching.

**Frontend state:** Replace products/categories/projects/blog arrays consumer by consumer.

**Database impact:** Reviewed seed/static data import and query indexes; preserve fixture source until verified.

**API impact:** Public list/detail/filter/sort/pagination contracts.

**Redis impact:** Versioned public cache and after-commit invalidation if justified.

**Authentication dependency:** Public read; admin publication still permissioned.

**Required implementation:** Public DTOs, media URLs, Persian search, deterministic pages, rating aggregates.

**Validation gates:** Visibility/query/cache/PostgreSQL contract tests and real-data E2E.

**Frontend integration:** Async/loading/error/empty/404 SEO behavior; remove each static file only after passing.

**QA:** Draft/future exclusion, filters/sorts/search, pagination boundaries, cache invalidation.

**Rollback strategy:** Explicit frontend feature flag may return to static read data temporarily; never mix writes.

**Laravel retirement condition:** Confirms Laravel is unnecessary for storefront reads.

**Exit criteria:** Storefront discovery/content renders real PostgreSQL data.

## MIG-08 — Customer identity and account

**Goal:** Replace hardcoded OTP/mock user with Django customer sessions/profile/address.

**Why now:** Durable cart/order ownership requires a real customer identity.

**Dependencies:** MIG-02, MIG-03A, MIG-03B, MIG-04, and provider approval.

**Laravel state:** Historical OTP docs/config only; no route to retire.

**Django state:** OTP challenge/delivery, unified User customer behavior, profile/address APIs.

**Frontend state:** Real request/verify/logout/me/account/address flow.

**Database impact:** OTP audit/challenge as designed, profile/address tables, indexes/retention.

**API impact:** Customer auth/me/address endpoints with ownership and throttling.

**Redis impact:** OTP counters/challenges and sessions. Decide here whether provider delivery requires a background runtime; do not assume Celery.

**Authentication dependency:** Reuses session/CSRF foundation; mobile normalization finalized.

**Required implementation:** Provider adapter, expiry/attempt/resend/rate limits, generic errors, audit.

**Validation gates:** Real provider sandbox, replay/race/throttle/session/CSRF/ownership tests.

**Frontend integration:** Remove code `12345` and mock identity only after E2E.

**QA:** Login/reload/logout/inactive, delayed/duplicate delivery, cross-user address access.

**Rollback strategy:** Roll back Django release/provider; disable customer login rather than restore hardcoded OTP.

**Laravel retirement condition:** Django owns all active identity.

**Exit criteria:** Customer account is secure, durable, and observable.

## MIG-09 — Cart and favorites

**Goal:** Move localStorage commerce intent to Django/PostgreSQL with guest/auth merge.

**Why now:** Customer identity and authoritative public Product data exist.

**Dependencies:** MIG-07–08.

**Laravel state:** No implementation.

**Django state:** Guest token, cart lines, favorites, ownership, merge, server price/availability projection.

**Frontend state:** Replace ShopProvider authority; local storage may retain only an opaque guest identifier.

**Database impact:** Add cart/line/favorite tables, uniqueness/expiry indexes.

**API impact:** Idempotent add/set/remove/clear/read and merge semantics.

**Redis impact:** Optional cache/rate limits; PostgreSQL remains authoritative.

**Authentication dependency:** Optional guest; merge on verified customer session.

**Required implementation:** Deterministic conflict/quantity/invalid Product behavior and merge policy.

**Validation gates:** Ownership, concurrent updates, duplicate requests, login merge, repricing, expiry tests.

**Frontend integration:** Cart/favorite badges/pages use server result and real reload states.

**QA:** Guest-to-user, two-device behavior, unavailable Product, quantity conflict.

**Rollback strategy:** Prior Django release/database-compatible path; do not return server state to local-only authority.

**Laravel retirement condition:** Not applicable; establishes Django-only commerce state.

**Exit criteria:** Persistent cart/favorites survive reload/login and never trust frontend totals.

## MIG-10 — Orders, checkout, and inventory reservation

**Goal:** Create authoritative, idempotent order placement without oversell.

**Why now:** Identity, cart, catalog, and PostgreSQL concurrency foundations are ready.

**Dependencies:** MIG-07–09; approved shipping/order rules.

**Laravel state:** No implementation and no safe fallback after first order write.

**Django state:** Order state machine, immutable snapshots, totals, reservation/movement, expiry/release.

**Frontend state:** Real checkout/customer/address/order confirmation/history.

**Database impact:** Add order/line/address snapshot/reservation/movement/idempotency tables and constraints.

**API impact:** Validate/confirm checkout and order read contracts; server totals authoritative.

**Redis impact:** Durable idempotency remains in PostgreSQL. If reservation expiry or notifications require scheduled/background execution, use the background runtime selected by that point or introduce one here with an explicit gate.

**Authentication dependency:** Approved guest checkout decision; customer ownership always enforced.

**Required implementation:** Transaction/locks, state transitions, reservation expiry, audit trail.

**Validation gates:** Concurrent last-item checkout, duplicate idempotency, rollback, expiry, money/snapshot integrity.

**Frontend integration:** No static shipping/free-total assumptions; conflict/reprice confirmation.

**QA:** Failure at every transaction boundary; add worker redelivery tests only if background execution is introduced.

**Rollback strategy:** Previous compatible Django release/forward-fix only; never Laravel/localStorage.

**Laravel retirement condition:** Laravel becomes categorically invalid for commerce writes.

**Exit criteria:** Order creation is durable, auditable, and oversell-safe.

## MIG-11 — Payments and engagement

**Goal:** Complete payment lifecycle and replace localStorage contact/newsletter behavior.

**Why now:** Payments require stable orders; engagement can share provider/task controls.

**Dependencies:** MIG-02, MIG-08, MIG-10, real provider approval.

**Laravel state:** Fake config/reference only; no implementation.

**Django state:** Payment attempts/events, signed callback, verify/reconcile/retry; contact/newsletter records/tasks.

**Frontend state:** Redirect/return/pending/failure/success/retry, contact/newsletter real states.

**Database impact:** Add payment/event/idempotency/submission/subscription tables and retention rules.

**API impact:** Payment initiation/status/callback plus engagement submission contracts.

**Redis impact:** Throttles may use Redis, but no payment truth is stored only in Redis. Payment reconciliation/notification is a concrete point where a background runtime may be required; select or reuse it explicitly rather than assuming Celery.

**Authentication dependency:** Order ownership/session; callbacks authenticate provider signatures, not browser session.

**Required implementation:** Provider abstraction, signature verification, server-to-server confirmation, replay protection, operator reconciliation.

**Validation gates:** Sandbox and simulated timeout/duplicate/out-of-order callback, reconciliation, abuse/rate-limit tests.

**Frontend integration:** Never trust query-string payment status; poll/render server order/payment state.

**QA:** Full paid/failed/abandoned/retried path plus notification failure.

**Rollback strategy:** Prior Django provider integration/forward-fix; pause initiation while continuing callbacks/reconciliation.

**Laravel retirement condition:** No SMS/payment/contact/newsletter runtime expectation remains.

**Exit criteria:** Approved final commerce/engagement flows are operationally recoverable.

## MIG-12 — Final Django-only cutover and Laravel archive

**Goal:** Remove Laravel from active backend operation and preserve it as historical source only.

**Why now:** All required responsibilities and consumers have moved.

**Dependencies:** MIG-01–11 and accepted observation windows.

**Laravel state:** All routes retired, queue drained, source tagged/frozen.

**Django state:** Sole API, schema, auth, RBAC, Redis, media, and business owner, plus sole owner of any background runtime actually introduced.

**Frontend state:** Zero Laravel URLs/contracts/fallbacks in source, build, environment, or runtime.

**Database impact:** Final fingerprint/backup; legacy table deletion explicitly deferred.

**API impact:** Proxy/routes point only to Django/BFF.

**Redis impact:** Stop Laravel clients; preserve legacy keys through rollback window, then targeted cleanup separately.

**Authentication dependency:** Django-only sessions/users fully operational.

**Required implementation:** Remove Laravel services/routes/secrets from active deployment; historical marker/archive documentation.

**Validation gates:** Dependency scans, zero traffic/connections, full E2E/restore/DR drill, operational sign-off.

**Frontend integration:** Production smoke of all approved flows on Django-only runtime.

**QA:** Full regression plus synthetic/real canaries for a complete observation window.

**Rollback strategy:** Prior compatible Django release/infra; Laravel route fallback only for a still-compatible pre-declared read slice during the final window, never Django-only writes.

**Laravel retirement condition:** Every criterion in `19-laravel-retirement-plan.md` passes.

**Exit criteria:** No running system depends on Laravel; source remains archived/read-only.

## Hard gates

1. No schema ownership transfer without empty and restored-clone PostgreSQL parity.
2. No exposed admin Django API without MIG-03A session authentication and anonymous/inactive/non-staff protection.
3. No Admin Product action cutover without MIG-03B action-level authorization and allow/deny tests.
4. No frontend mock deletion before real API E2E passes.
5. No dual writes or automatic cross-backend replay of ambiguous writes.
6. No endpoint retirement before contract/DB tests, observation, and rehearsed rollback.
7. No payment cutover without a real provider, callback verification, idempotency, and reconciliation.
8. No rollback of Django-only paid/order state to Laravel or browser storage.
9. No Laravel runtime retirement until Django owns schema/auth/RBAC/Redis/media, every introduced background responsibility, and frontend has zero dependency.
10. No production-readiness claim without Docker Compose, PostgreSQL, Redis, applicable object storage, backup, and restore validation. Background-runtime validation is required only if such a runtime has been introduced.

## First recommended implementation

Begin with **MIG-01**. It is read-only with respect to business data and prevents every later decision from relying on assumed production schema or unused Laravel scaffolding. MIG-02, MIG-03A, MIG-03B, and the MIG-04 schema-ownership gate follow. MIG-05 remains the first major real frontend/backend business vertical slice; Product UI work must not jump ahead of the security and database gates.
