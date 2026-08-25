# Laravel retirement and archive plan

Status: PLANNED

## Retirement criteria

Laravel can leave active runtime only when all of the following are true:

- Every required routed Laravel endpoint is migrated or explicitly retired.
- Required Django-only public/customer/commerce APIs for the approved product are live.
- Django owns authentication, authorization, sessions, schema migrations, Redis responsibilities, uploads, storage metadata/lifecycle, and every background responsibility actually introduced. Laravel retirement does not require Celery when no approved capability uses it.
- Empty PostgreSQL bootstrap and existing-database adoption are proven.
- Frontend and BFF contain no Laravel URL, fallback, type/contract import, or operational dependency.
- No proxy, Compose, deployment, cron, worker, healthcheck, secret, or runbook routes to Laravel.
- Laravel queues are inventoried/drained; no producer remains.
- Referenced media no longer depends on Laravel storage.
- Parity, PostgreSQL, auth, media, commerce, frontend, and E2E gates pass.
- Production observation and rollback window are accepted.
- Protected database/object backups and restore evidence exist.

## Runtime removal sequence

1. Freeze Laravel source/features/migrations.
2. Retire each route after its individual observation gate.
3. Confirm zero traffic and zero database sessions from Laravel credentials.
4. Drain/stop Laravel worker and disable schedules.
5. Remove Laravel from active routing and Compose/deployment definitions in a separately approved change.
6. Revoke Laravel-only runtime credentials after rollback window.
7. Retain legacy framework tables until a separately approved, backed-up cleanup.

## Archive strategy

- Tag the exact final Laravel source and record lockfiles/runtime versions.
- Preserve repository history and final OpenAPI/docs/migration list.
- Add a `HISTORICAL / DO NOT DEPLOY / NO NEW FEATURES` marker in an approved archive change.
- Preserve schema fingerprint, data export mapping, route parity evidence, and recovery instructions.
- Remove production routing/deploy permissions while retaining read-only source access.
- Do not delete Laravel immediately; source retention is independent of runtime retirement.

## Post-retirement verification

Scan code, built frontend assets, environment/configuration, DNS/proxy rules, Compose, CI/CD, monitoring, secrets, database connections, Redis clients/keys, queues, cron, and storage access. Observe a full operational window with Django-only traffic and execute a restore drill. Any active dependency fails retirement.

## Legacy cleanup

Dropping Laravel framework tables, Redis keys, storage artifacts, images, or credentials is a later destructive task requiring its own inventory, backup, owner approval, and recovery plan. It is not part of route retirement.
