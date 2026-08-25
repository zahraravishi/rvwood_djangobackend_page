# Runtime and infrastructure gaps

## Database ownership

- Local/production set `LEGACY_SCHEMA_MANAGED=False`.
- Domain and join models follow that unmanaged setting.
- The legacy router blocks catalog/inventory/projects/content migrations.
- No app contains a migrations package.
- Test settings switch models to managed and create isolated SQLite tables.
- Django maps an existing approved schema but does not currently own it.

### Fresh database limitation

Compose starts an empty PostgreSQL 17 database and does not bootstrap STEP 01 tables. `/up`, `/ready`, and `/ping` may pass because readiness only runs `select 1` and cache I/O, while Product APIs fail against missing tables. A schema-ready restored/approved database is required until ownership cutover.

## Authentication migrations

There are no auth apps, identity models, or auth migrations. Future auth work intersects the schema-ownership boundary and must follow STEP 03A.

## PostgreSQL validation

- Default native URL targets `127.0.0.1:5432/rvwood`; Compose uses service `postgres`.
- Real Product behavior is not covered by current PostgreSQL tests.
- The only marked test runs `select version()`.
- Partial unique constraints, JSONB/types, locks, races, sequences, foreign keys, and schema parity remain unproved.

## Redis and readiness

- `REDIS_URL` selects django-redis; empty URL selects LocMem.
- `/ready` checks DB plus cache set/get/delete.
- Cache failure produces a safe 503.
- Real Redis execution is not evidenced by current records.

## Docker and ports

- Compose defines Django/Gunicorn, PostgreSQL 17, and Redis 7.
- Default ports: frontend 3000, Django 8001, PostgreSQL 5432, Redis 6379.
- Docker CLI was unavailable on the audit host.
- No relevant runtime listener/process was observed; services were not started.

## Frontend/backend topology

- Frontend has no backend URL, BFF route, proxy, or rewrite.
- Django has no CORS package/configuration.
- Architecture assumes a same-origin Next.js/BFF boundary that is not implemented.
- Direct cross-origin calls would require explicit origin, credential, and CSRF design.

## Environment variables

- Django has a tracked `.env.example` for settings, secrets, hosts, PostgreSQL, Redis, service/version, logs, and ports.
- No actual backend `.env` was observed.
- Frontend has no `.env`, `.env.example`, or referenced integration variable.

## Readiness verdict

`/ready` proves generic database/cache connectivity, not presence of required RV Wood tables.

**PARTIALLY READY as repository scaffolding; NOT READY as a verified integrated runtime.**
