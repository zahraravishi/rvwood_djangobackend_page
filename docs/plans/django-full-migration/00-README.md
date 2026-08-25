# RV Wood complete Django migration

Status: PLANNED

Plan date: 2026-08-25

## Decision

RV Wood will move to a Django-only backend. Laravel is a temporary, read-only parity and rollback reference; it is not a permanent coexistence target. New backend capability is implemented only in Django, and no business event is dual-written.

The intended runtime is:

```text
Browser -> same-origin Next.js/BFF -> Django REST API -> PostgreSQL
                                             `-> Redis cache/sessions/coordination
```

This is the infrastructure baseline: Django, PostgreSQL, Redis, and Docker Compose. A background worker/scheduler is added later only when an approved capability has a concrete asynchronous requirement; it is not a MIG-02 prerequisite.

## Evidence baseline

This plan was derived from the current source in:

- `frontend/src`, `frontend/tests`, and frontend configuration;
- `backend/django/apps`, `rvwood`, tests, `openapi.yaml`, Compose, and current docs;
- `backend/laravel/app`, routes, migrations, tests, `openapi.yaml`, configuration, and historical docs;
- shared `backend/compose.yaml`.

The source proves seven routed Laravel endpoints: root, two health endpoints, ping, and three Product aggregate operations. Six have Django counterparts; the Laravel-only root is informational and can retire. This is route coverage, not production readiness: Django does not own schema, auth, public APIs, uploads, commerce, or a frontend consumer.

## Approved architecture decisions

| Concern | Decision |
|---|---|
| Final backend | Django only |
| Cutover | Endpoint/slice routing, no dual writes |
| Existing data | Treat every PostgreSQL table as potentially populated |
| Identity | One custom Django User supporting admin email/password and customer mobile/OTP |
| Browser transport | Django sessions through a same-origin Next.js BFF, HttpOnly cookie and CSRF |
| Authorization | `is_staff` boundary plus Django Groups/Permissions and customer ownership checks |
| Media | Local development storage and S3-compatible production storage |
| Background runtime | Not part of the baseline; select and add only at the first approved asynchronous use case |
| Commerce scope | Required final Django product scope, but new implementation rather than Laravel parity |

## Plan boundaries

This package is migration design only. It does not authorize application changes, migrations, schema changes, dependency installation, traffic routing, or Laravel removal. Each implementation step requires separate approval and must satisfy its gates.

## Documents

1. [Current system state](01-current-system-state.md)
2. [Laravel inventory](02-laravel-inventory.md)
3. [Django inventory](03-django-inventory.md)
4. [Frontend inventory](04-frontend-inventory.md)
5. [Laravel/Django matrix](05-laravel-django-matrix.md)
6. [Endpoint migration matrix](06-endpoint-migration-matrix.md)
7. [Database schema ownership](07-database-schema-ownership-plan.md)
8. [PostgreSQL data safety](08-postgresql-data-safety-plan.md)
9. [Redis migration](09-redis-migration-plan.md)
10. [Authentication migration](10-authentication-migration-plan.md)
11. [RBAC migration](11-rbac-migration-plan.md)
12. [Product domain migration](12-product-domain-migration.md)
13. [Media/upload migration](13-media-upload-migration.md)
14. [Storefront migration](14-storefront-migration.md)
15. [Frontend real-data cutover](15-frontend-real-data-cutover.md)
16. [Docker runtime](16-docker-runtime-plan.md)
17. [Test parity](17-test-parity-plan.md)
18. [Cutover and rollback](18-cutover-and-rollback-plan.md)
19. [Laravel retirement](19-laravel-retirement-plan.md)
20. [Prioritized roadmap](20-prioritized-migration-roadmap.md)

## Status language

- **MIGRATED**: Django behavior is implemented and parity-tested; this does not imply frontend cutover.
- **PARTIAL**: meaningful implementation exists but one or more required gates are missing.
- **NOT MIGRATED**: required Laravel behavior has no proven Django equivalent.
- **DJANGO ONLY**: required target capability is new work rather than Laravel parity.
- **LARAVEL ONLY**: runtime behavior currently exists only in Laravel.
- **SAFE TO RETIRE**: consumers, data behavior, tests, observation, and rollback gates are complete.
- **BLOCKED**: a named prerequisite prevents safe implementation/cutover.

## Superseded assumptions

Existing documents that describe indefinite Laravel/Django coexistence or Laravel as the final production backend are transitional or historical. They remain useful evidence and are not rewritten by this plan. The approved target in this package is complete Django ownership.

## Cross-check of existing plans

| Existing document | Existing position | Resolution in this plan |
|---|---|---|
| `backend/laravel/docs/README.md` and `02-MASTER-AI-PROMPT.md` | Laravel is the production API target | **SUPERSEDED** by the approved Django-only target; retain as historical product/reference material |
| `backend/laravel/docs/03-ARCHITECTURE-AND-DATA-MODEL.md`, `04-API-CONTRACT.md`, `05-FRONTEND-MIGRATION.md` | Sanctum bearer token held by a Next.js BFF and Laravel APIs | **SUPERSEDED**; target is Django session authentication through the BFF |
| `backend/laravel/docs/07-SPRINTS-AND-TASKS.md` | Full future functionality is implemented in Laravel | **SUPERSEDED as implementation direction**; useful only as candidate product scope |
| `backend/docs/implementation/DJANGO-MIGRATION.md` | Endpoint-by-endpoint coexistence, no dual writes, Laravel rollback | **TRANSITIONALLY COMPATIBLE**; coexistence ends at MIG-12 rather than continuing indefinitely |
| `backend/django/docs/architecture/DJANGO-ARCHITECTURE.md` | Exact fingerprint/initial migrations; no blind `--fake-initial` | **ADOPTED** by MIG-04 |
| `backend/django/docs/plans/STEP-03A-admin-authentication/` | Detailed admin-authentication plan; originally left strategy and identity model open | **DETAILED PLAN FOR MIG-03A**; use Django sessions through the same-origin BFF and a project-wide custom User, while customer OTP remains MIG-08 and authorization remains MIG-03B |

No existing document is modified by this package. Before implementing a superseded area, its active implementation plan must be reconciled or explicitly replaced so engineers do not follow two authentication/runtime targets.
