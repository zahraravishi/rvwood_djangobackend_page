# 10 - Future RBAC Boundary

Status: PLANNED

## Goal

Ensure STEP 03A exposes a stable authenticated identity boundary that STEP 03B can authorize later without rewriting authentication.

## Why this phase exists

Authentication and authorization must integrate cleanly while remaining separate deliverables.

## Inputs / Existing Context

Authenticated request identity, shared `AdminAPIView`, selected User model, and current Product API boundary.

## Tasks

Document future integration points for possible:

- Roles.
- Permissions.
- Role assignments.
- Action permissions.
- Object or scope permissions.

Specify where future DRF permission classes and policy checks should attach. Ensure authentication returns a stable identity key and active status without embedding speculative business roles in tokens, sessions, endpoints, or the identity model.

## Decisions Required

Only decide the technical extension points and identity references needed by STEP 03B. Do not decide role names or permission matrices.

## Scope

Architectural compatibility with future authorization.

## Out of Scope

Creating role/permission tables, assigning roles, business role names, per-action rules, object scopes, or authorization UI.

## Validation / Acceptance Criteria

- STEP 03A answers only who the admin is.
- `AdminAPIView` remains a clear permission integration point.
- Authentication credentials need not be reissued whenever permissions change, unless the selected strategy explicitly and safely handles this.
- No business role is invented.

## Deliverable

A concise STEP 03B integration boundary and deferred-work list.

## Stop Conditions

Stop if the selected authentication architecture hard-codes authorization claims that cannot be revoked or changed safely.

## Next Phase

Proceed to [11 - Authentication Tests](11-auth-tests.md).
