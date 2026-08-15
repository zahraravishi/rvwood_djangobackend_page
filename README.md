# RV Wood Django backend

Django + Django REST Framework is the intended primary RV Wood backend. Laravel remains historical/parity/rollback reference during migration.

## Runtime

- Python 3.12
- Django 5.2 LTS
- Django REST Framework 3.17
- uv with committed `uv.lock`
- PostgreSQL 17 and Redis 7 for real development/production

## Native development

```bash
uv sync --frozen
cp .env.example .env
uv run pytest
uv run python manage.py check
uv run python manage.py runserver 0.0.0.0:8001
```

Update local environment values without committing secrets. Native development expects PostgreSQL on `127.0.0.1:5432` by default. Redis may run on `127.0.0.1:6379`, or set `REDIS_URL=` to use Django's process-local in-memory cache.

The application maps the existing PostgreSQL schema and does not create it. See [Django infrastructure](docs/architecture/DJANGO-INFRASTRUCTURE.md) before configuring a development database.

## Docker Compose development

The repository includes Django, PostgreSQL 17, and Redis 7 services. Compose injects container-specific database and cache URLs that use the `postgres` and `redis` service names.

```bash
cp .env.example .env
docker compose up --build
```

The API is available at `http://127.0.0.1:8001`. Useful commands:

```bash
docker compose logs -f django-app
docker compose ps
docker compose down
```

`docker compose down` stops the services without deleting PostgreSQL or Redis data. Deleting named volumes is intentionally not part of the normal workflow.

An empty Compose PostgreSQL volume does not contain the approved STEP 01 schema, so health endpoints can work while Product APIs cannot. Restore a schema-ready development database until the dedicated Django schema-ownership transition is complete.

The container defaults to local settings. Production must set `DJANGO_SETTINGS_MODULE=rvwood.settings.production` and provide a strong secret, exact hosts, `DATABASE_URL`, and `REDIS_URL`.

## Quality checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run python manage.py check
uv run python manage.py spectacular --file /tmp/rvwood-openapi.yaml --validate
diff -u openapi.yaml /tmp/rvwood-openapi.yaml
npx --yes @stoplight/spectral-cli lint openapi.yaml --ruleset .spectral.yaml
```

SQLite tests use `rvwood.settings.test` and explicitly manage isolated tables. PostgreSQL-marked tests skip when PostgreSQL is unavailable.

## Database ownership

**Current:** Laravel migrations own the shared schema; Django models are unmanaged outside tests.

**Target:** Django becomes the sole schema owner only after the documented PostgreSQL clone, fingerprint, migration-baseline, and fake-application verification. Never run Django migrations against the shared database during the current phase.

## Current API

- `GET /up`
- `GET /ready`
- `GET /api/v1/ping`
- `POST /api/v1/admin/products`
- `GET /api/v1/admin/products/{product}`
- `PATCH /api/v1/admin/products/{product}`

See [architecture](docs/architecture/DJANGO-ARCHITECTURE.md), [infrastructure](docs/architecture/DJANGO-INFRASTRUCTURE.md), and [implementation records](docs/implementation/README.md).

## Production limitations

Admin endpoints currently have no authentication or RBAC and are not production-secure. PostgreSQL concurrency/schema parity, Redis readiness, Docker runtime, uploads, list/search, and later modules remain unvalidated or deferred.
