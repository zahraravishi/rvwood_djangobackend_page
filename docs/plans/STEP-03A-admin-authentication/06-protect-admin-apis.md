# 06 - Protect Existing Admin APIs

Status: PLANNED

## Goal

Require an authenticated administrator identity at the existing admin API boundary without adding authorization policy.

## Why this phase exists

STEP 02A Product endpoints are currently exposed through `AllowAny` and are not production-safe.

## Inputs / Existing Context

- Selected authentication mechanism.
- Existing shared `AdminAPIView`.
- Current Product routes, behavior, tests, envelopes, and errors.

## Tasks

Plan authentication enforcement for:

- `POST /api/v1/admin/products`
- `GET /api/v1/admin/products/{product}`
- `PATCH /api/v1/admin/products/{product}`

Keep public:

- `GET /up`
- `GET /ready`
- `GET /api/v1/ping`

Define the shared DRF authentication boundary, authenticated identity availability on requests, and normalized unauthenticated response. Preserve existing Product serializers, validators, writer, selector, transaction behavior, and domain errors.

## Decisions Required

Decide whether all active authenticated admin identities pass STEP 03A or whether only Django-native staff status is the minimal identity gate. Do not introduce role/action permissions.

## Scope

Authentication presence and active-account enforcement.

## Out of Scope

RBAC, business roles, per-action permission checks, object permissions, Product behavior changes, and public endpoint protection.

## Validation / Acceptance Criteria

- All three Product endpoints reject unauthenticated calls consistently.
- Authenticated calls reach unchanged STEP 02A behavior.
- Health and ping endpoints remain public.
- Authentication failures retain request IDs and sanitized envelopes.
- No STEP 02A test coverage is weakened.

## Deliverable

A precise protection plan centered on the shared admin API boundary.

## Stop Conditions

Stop if protection requires rewriting catalog business logic or prematurely defining RBAC.

## Next Phase

Proceed to [07 - Password Security](07-password-security.md).
