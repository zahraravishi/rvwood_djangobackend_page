# 11 - Authentication Tests

Status: PLANNED

## Goal

Define substantive tests proving authentication behavior, security boundaries, schema isolation, and unchanged STEP 02A behavior.

## Why this phase exists

Status-only tests cannot demonstrate credential lifecycle, revocation, CSRF, ownership boundaries, or regression safety.

## Inputs / Existing Context

Final auth strategy, identity model, API contract, browser security model, Product API tests, and database boundary.

## Tasks

### Login

- Valid credentials establish the selected authenticated state.
- Invalid password is rejected safely.
- Unknown account is rejected without enumeration.
- Inactive account is rejected without revealing status.
- Malformed or non-JSON requests use existing safe errors.
- Response and logs exclude credentials and secret material.

### Logout

- Authenticated logout succeeds.
- Unauthenticated behavior matches the contract.
- Session/token/refresh state is invalidated.
- Reuse after logout fails.

### Current user

- Authenticated request returns only intentional identity fields.
- Unauthenticated request is rejected.

### Existing Product admin APIs

- Unauthenticated create is rejected.
- Unauthenticated show is rejected.
- Unauthenticated PATCH is rejected.
- Authenticated identity reaches existing successful and validation behavior.
- Existing STEP 02A transaction, omission, ownership, and conflict tests remain intact.

### Mechanism-specific security

Cover CSRF, cookie flags, fixation/rotation, expiry, revocation, token transport, or refresh behavior as applicable. Add migration/router tests proving legacy tables are untouched.

## Decisions Required

Choose fixture strategy and unit/API/PostgreSQL split without weakening production behavior for SQLite.

## Scope

Focused auth, security, migration-boundary, and Product-protection tests plus full regression suite.

## Out of Scope

STEP 03B permission cases, frontend E2E, customer auth, performance/load testing, and MFA.

## Validation / Acceptance Criteria

Tests assert response bodies, headers/cookies, database/session state, and reuse failure, not only status codes. All existing STEP 02A tests remain meaningful.

## Deliverable

An exact test matrix mapped to implementation requirements and validation commands.

## Stop Conditions

Stop if tests can pass only by weakening CSRF, permissions, password behavior, or legacy schema safeguards.

## Next Phase

Proceed to [12 - OpenAPI Authentication Contract](12-openapi-auth-contract.md).
