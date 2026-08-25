# 04 - Authentication Database Boundary

Status: PLANNED

## Goal

Define a safe boundary between Django-owned authentication tables and the transitional Laravel-owned catalog schema.

## Why this phase exists

STEP 03A may require Django migrations while Product, Category, Variant, Inventory, and related legacy tables must remain unmanaged and unchanged.

## Inputs / Existing Context

- Selected identity model.
- `LEGACY_SCHEMA_MANAGED` behavior.
- Legacy schema router.
- Existing unmanaged domain models.
- Test-only managed schema behavior.
- Current PostgreSQL ownership plan.

## Tasks

Plan:

- Which auth, content-type, permission, and session tables Django must own.
- Which application label owns any custom identity migration.
- How the database router allows Django auth migrations while continuing to block legacy-domain migrations.
- Migration checks that prove Product/Category/Variant tables are untouched.
- SQLite test behavior versus PostgreSQL development behavior.
- Safe migration execution on empty and schema-ready databases.
- Rollback and inspection steps for migration failures.

## Decisions Required

Record the exact Django-owned table/app boundary and approved migration commands. Django session tables are required by the selected strategy; token/JWT tables are not.

## Scope

Authentication schema only.

## Out of Scope

Legacy schema ownership transfer, catalog migrations, fake baselines, Product schema changes, and speculative RBAC tables.

## Validation / Acceptance Criteria

- Auth migrations are isolated and reviewable.
- No legacy model changes to `managed=True`.
- Migration planning detects unexpected legacy operations.
- PostgreSQL-specific validation requirements are explicit.
- Test settings do not conceal production-router defects.

## Deliverable

A migration-boundary plan that can be implemented without altering the approved STEP 01 schema.

## Stop Conditions

Stop if Django cannot create required auth tables without touching legacy tables or if migration output contains unexpected domain operations.

## Next Phase

Proceed to [05 - Authentication API Contract](05-auth-api-contract.md).
