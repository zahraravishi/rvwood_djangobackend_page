# 05 - Authentication API Contract

Status: PLANNED

## Goal

Define the minimal stable admin authentication API and lifecycle.

## Why this phase exists

Implementation, browser security, OpenAPI, tests, and frontend integration need one explicit contract.

## Inputs / Existing Context

Use the selected authentication strategy, identity decision, current `data/meta.request_id` and `error/meta.request_id` envelopes, and normalized exception behavior.

## Tasks

Specify the approved endpoints:

- `POST /api/v1/admin/auth/login`
- `POST /api/v1/admin/auth/logout`
- `GET /api/v1/admin/auth/me`

For each, define:

- Request fields and content type.
- Success status and intentional response data.
- Credential/session/token side effects.
- Unauthenticated, invalid-credential, inactive-account, malformed-request, and conflict behavior.
- Cookie/header behavior where applicable.
- Request-ID preservation.
- Safe non-enumerating messages.

## Decisions Required

Finalize exact payloads, response shapes, statuses, credential transport, logout idempotency/unauthenticated behavior, and public-versus-protected endpoint classification.

## Scope

Login, logout, and current administrator identity.

## Out of Scope

Public admin registration, customer registration, RBAC, MFA, social login, password recovery, password change, and account management unless separately approved.

## Validation / Acceptance Criteria

- Contract preserves existing envelopes.
- No password, password hash, token secret, session key, or unnecessary identity detail is returned.
- Unknown and incorrect-password behavior resists enumeration.
- Runtime, tests, and OpenAPI can implement the same contract.

## Deliverable

An implementation-ready endpoint contract.

## Stop Conditions

Stop if the endpoint contract conflicts with the selected browser security or revocation model.

## Next Phase

Proceed to [06 - Protect Existing Admin APIs](06-protect-admin-apis.md).
