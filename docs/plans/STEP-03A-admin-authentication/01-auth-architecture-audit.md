# 01 - Authentication Architecture Audit

Status: PLANNED

## Goal

Establish an evidence-backed description of the current Django authentication and security boundary before choosing or implementing an authentication mechanism.

## Why this phase exists

Authentication affects settings, middleware, database ownership, browser security, API errors, tests, and deployment. A strategy chosen without inspecting the current repository could conflict with the unmanaged legacy schema or existing API contract.

## Inputs / Existing Context

- Django apps and project URL structure.
- Base, local, test, and production settings.
- DRF parser, renderer, authentication, permission, and exception configuration.
- `AdminAPIView`, current authentication/permission classes, middleware, envelopes, and request IDs.
- Installed Django auth/User models, if any.
- Legacy schema router and managed/unmanaged model behavior.
- STEP 02A Product endpoints and tests.
- Docker, Compose, environment, readiness, OpenAPI, and architecture documents.

## Tasks

Perform a read-only inventory of:

- Installed apps, auth dependencies, middleware, and migration state.
- Current User/auth models and whether Django auth tables exist or are migratable.
- Global and admin-specific DRF authentication and permission defaults.
- 401, 403, validation, domain-conflict, and unexpected-error normalization.
- Request-ID propagation through authentication failures.
- Product admin routes and their current `AllowAny` exposure.
- Native, Docker, PostgreSQL, Redis, cookie, CSRF, host, and proxy configuration.
- Existing API, service, security, schema, and PostgreSQL tests.
- Current architecture and implementation documentation.

## Decisions Required

None. This phase gathers facts and records conflicts; it must not select or implement a strategy.

## Scope

Read-only Django repository inspection. Laravel may be consulted read-only only when parity evidence is genuinely necessary.

## Out of Scope

Code changes, migrations, auth selection, endpoint design, model creation, and permission implementation.

## Validation / Acceptance Criteria

- Every inspected path is listed.
- Current authentication exposure is stated explicitly.
- Current database ownership and migration constraints are recorded.
- Facts, inferences, and unresolved decisions are distinguished.
- Any material contradiction stops execution.

## Deliverable

A concise audit report that becomes the evidence input for phase 02.

## Stop Conditions

Stop if repository state contradicts the approved Django-primary direction, the legacy schema boundary cannot isolate auth migrations, or a missing deployment/browser requirement prevents responsible strategy comparison.

## Next Phase

Proceed to [02 - Authentication Strategy Decision](02-auth-strategy-decision.md) only after the audit is accepted.
