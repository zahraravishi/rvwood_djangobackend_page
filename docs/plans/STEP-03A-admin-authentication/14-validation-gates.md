# 14 - Validation Gates

Status: PLANNED

## Goal

Execute and record all available quality, migration, contract, and security checks before judging STEP 03A complete.

## Why this phase exists

Authentication cannot be approved solely from code inspection or SQLite tests.

## Inputs / Existing Context

Implemented authentication, focused tests, migration plan, OpenAPI, Docker/Compose configuration, and available host tooling.

## Tasks

Run the repository's actual commands for:

- Focused authentication tests.
- Full pytest.
- `python manage.py check`.
- Migration consistency and dry-run checks.
- Auth migrations on approved isolated databases.
- Ruff lint.
- Ruff format check.
- mypy.
- OpenAPI generation/validation.
- Deterministic OpenAPI diff.
- Spectral.
- `git diff --check`.

Where available, validate PostgreSQL auth tables, login/logout lifecycle, Redis/session behavior if selected, Docker startup, health, and protected endpoints.

Do not install system infrastructure automatically. If PostgreSQL, Redis, or Docker is unavailable, record exactly what did not run.

## Decisions Required

Determine which unavailable checks prevent completion versus permit `COMPLETE WITH LIMITATIONS`. Security-critical runtime behavior must not be inferred.

## Scope

STEP 03A validation and full regression confidence.

## Out of Scope

Weakening tests, changing schema constraints for SQLite, production deployment, STEP 03B, and STEP 02B.

## Validation / Acceptance Criteria

Record exact commands, test/assertion/pass/fail/skip counts, tool versions where relevant, and failures with root-cause classification. All required available checks pass without test weakening.

## Deliverable

A reproducible validation ledger for the final report.

## Stop Conditions

Stop and mark blocked when a required security or migration failure remains unresolved. Do not report unavailable infrastructure as passed.

## Next Phase

Proceed to [15 - Security Review](15-security-review.md).
