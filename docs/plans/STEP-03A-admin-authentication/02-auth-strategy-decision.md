# 02 - Authentication Strategy Decision

Status: PLANNED

## Goal

Validate and finalize the approved Django-session strategy for RV Wood administrators.

## Why this phase exists

The mechanism determines browser credential storage, CSRF obligations, revocation, deployment topology, tests, and future RBAC integration. Popularity is not evidence of suitability.

## Inputs / Existing Context

Use the accepted phase 01 audit, current same-origin Next.js/BFF direction, DRF boundary, production settings, and deployment constraints.

## Approved direction

The full migration roadmap selects Django session authentication through the same-origin Next.js BFF. The browser stores only HttpOnly session credentials; unsafe requests use CSRF protection. PostgreSQL-backed Django sessions may use Redis acceleration, but no background worker is required.

## Tasks

Use the following alternatives to validate the selected direction and record why they are rejected for this topology:

- Django session authentication.
- DRF token authentication.
- JWT access/refresh authentication.
- HttpOnly cookie-based variants.
- Same-origin Next.js/BFF-compatible approaches.

Compare each option for:

- Browser security and XSS/token-theft exposure.
- CSRF requirements and lifecycle.
- Login, logout, revocation, and refresh behavior.
- Session fixation protection.
- Operational simplicity and database/Redis dependencies.
- Horizontal deployment and proxy behavior.
- Testability and OpenAPI representation.
- Compatibility with future STEP 03B permissions.
- Compatibility with current response envelopes and errors.

Do not select JWT simply because it is popular.

## Decisions Required

Record the Django-session mechanism, rejected alternatives, rationale, credential transport/storage, lifecycle, revocation model, CSRF model, and production assumptions. Finalize session backend and cookie details. A different mechanism requires stopping and obtaining roadmap approval before dependent phases are implemented.

## Scope

Administrator authentication only.

## Out of Scope

Customer identity, permissions, business roles, MFA, social login, and password recovery.

## Validation / Acceptance Criteria

- The comparison uses explicit project evidence.
- Security and operational tradeoffs are recorded.
- Django sessions have a complete login/logout/me lifecycle.
- Browser and non-browser behavior are unambiguous.
- No secret is designed for browser-readable storage unless explicitly justified and reviewed.

## Deliverable

An accepted authentication decision suitable for implementation and later inclusion in the STEP 03A implementation record.

## Stop Conditions

Stop if the frontend/BFF deployment boundary is unknown and materially changes credential transport, or if the selected mechanism requires unapproved infrastructure.

## Next Phase

Proceed to [03 - Admin Identity Model](03-admin-identity-model.md).
