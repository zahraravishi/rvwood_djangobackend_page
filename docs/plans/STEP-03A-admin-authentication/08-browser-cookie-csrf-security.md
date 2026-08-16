# 08 - Browser, Cookie, and CSRF Security

Status: PLANNED

## Goal

Define the browser credential and CSRF security model implied by the selected authentication strategy.

## Why this phase exists

Cookie and browser behavior cannot be safely added as an afterthought. Session fixation, CSRF, XSS token theft, proxy TLS, and logout behavior depend on the transport model.

## Inputs / Existing Context

Phase 02 strategy, phase 05 endpoint contract, production cookie/HTTPS settings, trusted origins, and intended same-origin Next.js/BFF boundary.

## Tasks

For cookie/session-based authentication, specify:

- HttpOnly, Secure, SameSite, domain, path, and lifetime.
- CSRF token issuance, storage, request header/form usage, rotation, and failure response.
- Trusted origins and proxy/HTTPS assumptions.
- Session key rotation at login to prevent fixation.
- Logout invalidation and cookie clearing.
- Cross-origin policy and development differences.

For a non-cookie strategy, document equivalent browser storage/transport, XSS exposure, rotation, refresh, revocation, logout, and cross-origin protections.

Do not disable CSRF globally.

## Decisions Required

Finalize cookie/header names, SameSite policy, CSRF lifecycle, trusted-origin policy, credential inclusion behavior, expiry, and logout invalidation.

## Scope

Administrator browser/API credential transport.

## Out of Scope

Frontend implementation, broad CORS enablement, customer sessions, MFA, and production proxy implementation.

## Validation / Acceptance Criteria

- Browser-readable long-lived secrets are avoided or explicitly justified.
- CSRF is enforced wherever cookies authenticate state-changing requests.
- Login rotates session/token state as applicable.
- Logout invalidates server-side or refresh state and clears client credentials.
- Local exceptions do not weaken production defaults.

## Deliverable

A testable browser security contract.

## Stop Conditions

Stop if the frontend origin/deployment topology is unresolved and changes SameSite, CORS, or CSRF requirements.

## Next Phase

Proceed to [09 - Initial Admin Provisioning](09-initial-admin-provisioning.md).
