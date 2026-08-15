# RV Wood Django infrastructure

Status: CURRENT

## Purpose

This repository is independently runnable for native development and contains a self-contained Docker Compose topology for Django, PostgreSQL, and Redis. It does not depend on the historical Laravel repository for runtime configuration.

## Native development

Python 3.12 and `uv` are required. `uv sync --frozen` creates the locked environment. Local settings read `.env`; the example targets PostgreSQL at `127.0.0.1:5432` and Redis at `127.0.0.1:6379`.

Redis is optional for native development. Setting `REDIS_URL=` selects `LocMemCache`. PostgreSQL remains required for functional Product API development because SQLite is reserved for isolated tests.

## Docker development

`compose.yaml` defines only:

- `django-app`: builds the repository Dockerfile, runs Gunicorn as the existing non-root `rvwood` user, publishes port 8001, and exposes `/up`, `/ready`, and `/api/v1/ping`.
- `postgres`: PostgreSQL 17 Alpine, published on port 5432 by default.
- `redis`: Redis 7 Alpine with append-only persistence, published on port 6379 by default.

Compose waits for PostgreSQL and Redis health checks before starting Django. Django's container health check calls `/ready`, which verifies both a database query and a cache round trip.

## Environment wiring

Native Django reads `DATABASE_URL` and `REDIS_URL` from `.env`.

Compose deliberately overrides both values inside `django-app`:

- `DATABASE_URL` uses hostname `postgres` and the `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` local-development variables.
- `REDIS_URL` uses hostname `redis` and `REDIS_DB`.

Host ports may be changed through `DJANGO_PORT`, `POSTGRES_PORT`, and `REDIS_PORT`. Container ports and service DNS names remain stable.

The defaults are development-only. Production must use `rvwood.settings.production`, externally managed secrets, an exact allowed-host list, production database/Redis URLs, TLS, and an appropriate deployment orchestrator. This Compose file is not a production-secret mechanism.

## Persistent data

Named volumes keep service data outside Git:

- `postgres_data` -> `/var/lib/postgresql/data`
- `redis_data` -> `/data`

`docker compose down` preserves both volumes.

## Schema ownership limitation

Laravel migrations currently own the approved STEP 01 PostgreSQL schema. Django domain models remain unmanaged outside isolated tests, and the legacy schema router blocks Django application migrations.

Starting a new Compose PostgreSQL volume creates an empty database, not the RV Wood Product schema. `/up`, `/ready`, and `/api/v1/ping` can operate against that database, but Product Create/Edit endpoints require a restored or otherwise approved schema-ready development database.

Do not generate placeholder migrations, switch models to managed ownership, or fake a migration baseline. Django schema ownership requires the separately documented clone, fingerprint, exact migration, comparison, and cutover process.

## Commands

```bash
cp .env.example .env
docker compose up --build
docker compose ps
docker compose logs -f django-app
docker compose down
```

Health checks from the host:

```bash
curl --fail http://127.0.0.1:8001/up
curl --fail http://127.0.0.1:8001/ready
curl --fail http://127.0.0.1:8001/api/v1/ping
```

Dependency diagnostics:

```bash
docker compose logs postgres
docker compose logs redis
docker compose exec postgres pg_isready -U rvwood -d rvwood
docker compose exec redis redis-cli ping
```

If host ports are already occupied, change only the corresponding `*_PORT` value in the uncommitted `.env`. If `/up` succeeds but `/ready` fails, inspect PostgreSQL and Redis health/logs plus the effective `DATABASE_URL` and `REDIS_URL` inside `django-app`.
