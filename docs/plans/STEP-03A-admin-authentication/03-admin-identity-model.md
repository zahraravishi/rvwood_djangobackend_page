# 03 - Admin Identity Model

Status: PLANNED

## Goal

Finalize the approved project-wide custom Django identity representation required to authenticate administrators now and support customer identity later.

## Why this phase exists

The User model is an early, schema-sensitive Django decision. Changing it after migrations and production data exist is costly and risky.

## Inputs / Existing Context

Use the selected authentication strategy, current installed apps/migrations, legacy schema router, and Django's native auth capabilities.

## Approved direction

Use one custom Django User from the first auth migration. STEP 03A uses email/password for administrators. The same identity may later use a nullable normalized mobile for customer OTP in MIG-08; customer authentication and profile behavior remain out of scope here.

## Tasks

Record why Django's built-in User and a dedicated administrator identity model are rejected relative to the approved unified custom User.

Define only approved identity concepts:

- ID.
- Email or chosen login identifier.
- Password hash.
- `is_active`.
- `is_staff`.
- `is_superuser`.
- Created and updated timestamps where justified.
- Nullable normalized mobile reserved for the later customer identity slice.
- Optional legacy Laravel user reference only if the data audit proves it necessary.

Confirm how username/email uniqueness, normalization, manager behavior, admin provisioning, and authentication backends would work.

## Decisions Required

Record the custom User model, admin email login identifier, email/mobile uniqueness and normalization policy, inactive-account behavior, migration implications, and `AUTH_USER_MODEL` configuration.

## Scope

Project-wide identity schema and administrator authentication compatibility. Only the administrator lifecycle is implemented in STEP 03A.

## Out of Scope

Profiles, departments, avatars, preferences, audit history, business roles, customer OTP/login/profile behavior, and phone-dependent business behavior. The nullable mobile identity field itself is approved because changing `AUTH_USER_MODEL` later is unsafe.

## Validation / Acceptance Criteria

- No speculative business fields are introduced.
- The decision is compatible with first-admin provisioning.
- The migration impact is explicit.
- The custom User is justified as an early irreversible-sensitive choice and does not implement customer behavior early.
- Future RBAC can reference the identity without embedding roles into it.

## Deliverable

A decision record and exact model/migration requirements for the implementation phase.

## Stop Conditions

Stop if existing migrations/auth tables make the selected identity unsafe, or if identity ownership cannot be isolated from legacy tables.

## Next Phase

Proceed to [04 - Authentication Database Boundary](04-auth-database-boundary.md).
