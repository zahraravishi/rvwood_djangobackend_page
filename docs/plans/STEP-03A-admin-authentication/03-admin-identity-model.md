# 03 - Admin Identity Model

Status: PLANNED

## Goal

Choose the minimal Django identity representation required to authenticate administrators.

## Why this phase exists

The User model is an early, schema-sensitive Django decision. Changing it after migrations and production data exist is costly and risky.

## Inputs / Existing Context

Use the selected authentication strategy, current installed apps/migrations, legacy schema router, and Django's native auth capabilities.

## Tasks

Evaluate:

- Django's built-in User model.
- A project-specific custom User model.
- A dedicated administrator identity model.

Consider only identity concepts needed for authentication:

- ID.
- Email or chosen login identifier.
- Password hash.
- `is_active`.
- `is_staff`.
- `is_superuser`.
- Created and updated timestamps where justified.

Confirm how username/email uniqueness, normalization, manager behavior, admin provisioning, and authentication backends would work.

## Decisions Required

Record the selected model, login identifier, uniqueness/case policy, inactive-account behavior, migration implications, and whether `AUTH_USER_MODEL` is required.

## Scope

Minimal administrator identity and Django authentication compatibility.

## Out of Scope

Profiles, names not required for identity, phone numbers, departments, avatars, preferences, audit history, business roles, and customer identity.

## Validation / Acceptance Criteria

- No speculative business fields are introduced.
- The decision is compatible with first-admin provisioning.
- The migration impact is explicit.
- Custom User selection, if chosen, is justified as an early irreversible-sensitive choice.
- Future RBAC can reference the identity without embedding roles into it.

## Deliverable

A decision record and exact model/migration requirements for the implementation phase.

## Stop Conditions

Stop if existing migrations/auth tables make the selected identity unsafe, or if identity ownership cannot be isolated from legacy tables.

## Next Phase

Proceed to [04 - Authentication Database Boundary](04-auth-database-boundary.md).
