# STEP 00 — Platform Foundation

Status: CURRENT

## Goal

Provide a secure-by-default Django/DRF platform boundary with health checks, request tracing, stable JSON envelopes, environment configuration, OpenAPI, and engineering tooling.

## Scope

- `GET /up`
- `GET /ready`
- `GET /api/v1/ping`
- Request IDs, JSON rendering/parsing, exception normalization, settings, logging, Docker, uv, Ruff, mypy, pytest, and drf-spectacular.

## Out of Scope

Authentication/RBAC, queues, uploads, business APIs beyond STEP 02A, frontend changes, and infrastructure installation.

## Business Decisions

Times are UTC. API service/version values come from settings. Liveness has no dependencies; readiness requires database and configured cache.

## Django Architecture Decisions

Core infrastructure lives in `apps/core`. DRF Response is used consistently. Request IDs use middleware plus logging context. Unknown API exceptions are logged internally and returned as generic 500.

## Database Impact / Ownership

No schema change. Test settings create isolated SQLite mappings; local/production mappings remain unmanaged.

## API Endpoints

All three endpoints use the standard success envelope. Readiness returns 503 with safe dependency status when DB or cache fails.

## Validation Rules

JSON request bodies use DRF JSONParser. Unsupported content type is 415; unacceptable representation is 406. Valid incoming request IDs are preserved; invalid/missing values become UUIDs.

## Security Status

Security/CSRF/clickjacking middleware is installed. Production secrets, hosts, database, and Redis are required. Admin authentication remains absent.

## Files Created / Modified

- `apps/core/`
- `rvwood/settings/`, `rvwood/urls.py`, `manage.py`, WSGI/ASGI
- `pyproject.toml`, `uv.lock`, Docker/environment/ignore files
- `tests/api/test_platform.py`

## Tests

Locally executed coverage includes liveness, readiness, ping, dependency failure, request-ID preservation/replacement, wildcard Accept, and safe 415.

## Known Limitations

Redis readiness has not been executed against real Redis in this audit. Docker runtime is unavailable.

## Deferred Work

Authentication/RBAC, exact deployment proxy configuration, CORS for any approved direct-browser route, monitoring, queues, and production rollout.

## Debugging Map

- Health: `apps/core/views.py`
- Envelopes/exceptions: `apps/core/responses.py`, `apps/core/exceptions.py`
- Request IDs/logging: `apps/core/middleware.py`, `apps/core/logging.py`
- Settings: `rvwood/settings/`

## PostgreSQL Validation Status

Database readiness is locally exercised with SQLite. PostgreSQL connectivity/failure behavior remains unvalidated.
