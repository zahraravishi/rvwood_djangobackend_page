# Docker runtime plan

Status: PLANNED

## Target Compose topology

```text
Compose
|- django-web
|- postgres
`- redis
```

The current backend infrastructure baseline is exactly Django, PostgreSQL, Redis, and Docker Compose. The same-origin Next.js BFF is a frontend/deployment boundary and is not required to run as another service in the backend baseline Compose file. Laravel app and queue worker are removed only in the final runtime retirement step. Kubernetes is not introduced.

When a later approved capability proves a concrete asynchronous or scheduled requirement, extend Compose with only the selected worker and, if required, scheduler. That extension belongs to the capability slice introducing the need, not MIG-02.

## Current gaps

The root Compose still starts both backends and a Laravel worker. Its Django environment uses split `DB_*` values while Django settings read `DATABASE_URL`; healthcheck uses `/up` rather than dependency readiness. Standalone Django Compose already represents the target baseline services; final BFF/media and any later capability-driven worker topology remain separate work. These are planning findings, not changes made by this package.

## Service contract

- Build one immutable Django web image. If a later background runtime is approved, prefer the same application image with distinct, explicit worker/scheduler commands unless the selected tool requires otherwise.
- Run migrations as an explicit one-shot release task under a single owner, never independently in every web/worker replica.
- Web starts only after configuration and migration gate; process liveness uses `/up`; traffic readiness uses `/ready`.
- PostgreSQL and Redis have service healthchecks; startup dependency is helpful but applications must tolerate reconnects.
- Any future scheduler is singleton. Any future worker drains within a bounded grace period.
- Media dev volume is explicit; production object storage is external and credentials are secret-mounted/environment-managed.

## Environment contract

Document and validate `DJANGO_SETTINGS_MODULE`, secret key, allowed hosts, CSRF trusted origins, `DATABASE_URL`, Redis URLs separated by responsibility, session/cookie settings, object-storage endpoint/bucket/keys, frontend/BFF Django origin, logging level, request-ID headers, and provider credentials. Add background-runtime variables only in the later slice that selects such a runtime. Commit names/examples only, never secrets.

## Local, test, and production

- Local: Compose Django/PostgreSQL/Redis, local media volume when media begins, and explicit fake external providers. Add a worker/scheduler only after its capability is approved.
- Integration: disposable PostgreSQL/Redis/object-store substitute where applicable, migrations from empty, deterministic background processing only where introduced, and real HTTP E2E.
- Production: no fake SMS/payment/storage driver, TLS-aware proxy headers, backups, constrained resources, structured logs, controlled migration job.

## Runtime gates

Fresh `compose up` plus migrations bootstraps the Django/PostgreSQL/Redis baseline; restored-clone adoption succeeds; liveness/readiness fail correctly; Redis/PostgreSQL restarts recover; media persists when introduced; frontend reaches Django through the BFF; and no production route/process references Laravel at retirement. Worker/scheduler release and drain/redelivery gates apply only after a background runtime exists.
