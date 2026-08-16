# 12 - OpenAPI Authentication Contract

Status: PLANNED

## Goal

Make the committed OpenAPI document accurately describe authentication endpoints and protected/public boundaries.

## Why this phase exists

Clients and security reviewers must see the same credential mechanism and response contract that runtime enforces.

## Inputs / Existing Context

Final endpoint contract, selected authentication mechanism, existing drf-spectacular configuration, envelopes, Product operations, and public health operations.

## Tasks

Plan OpenAPI changes for:

- Login, logout, and current-user operations.
- The correct session, cookie, bearer, token, or JWT security scheme.
- Required security on all three Product admin operations.
- Explicit public security behavior for `/up`, `/ready`, and `/api/v1/ping`.
- 401, 403 where semantically applicable, 422, and safe error envelopes.
- Cookie/header and CSRF requirements where applicable.
- Intentional request/response examples without real secrets.

## Decisions Required

Finalize security-scheme type/name/location and operation-level security declarations based on runtime behavior, not preference.

## Scope

Only STEP 03A endpoints and security annotations for already-existing endpoints.

## Out of Scope

Documenting STEP 03B permissions, STEP 02B, customer authentication, or nonexistent APIs.

## Validation / Acceptance Criteria

- Generated and committed OpenAPI are deterministic.
- Contract matches executed authentication behavior.
- Protected operations cannot appear public.
- Public health operations do not falsely require auth.
- Spectral reports are recorded honestly.

## Deliverable

An implementation-ready OpenAPI change checklist.

## Stop Conditions

Stop if the selected mechanism cannot be represented accurately with the current schema generator without an explicit extension decision.

## Next Phase

Proceed to [13 - Authentication Documentation](13-auth-documentation.md).
