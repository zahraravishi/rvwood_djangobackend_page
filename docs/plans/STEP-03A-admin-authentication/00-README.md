# STEP 03A — Admin Authentication Foundation

Status: PLANNED

## STEP

STEP 03A — Admin Authentication Foundation

## Goal

Establish authenticated admin identity for the RV Wood Django backend.

STEP 03A answers:

> Who is the authenticated admin user?

STEP 03A does **not** yet answer:

> What is this user allowed to do?

Authorization belongs to **STEP 03B — RBAC / Permissions**.

## Relationship to the full migration roadmap

This package is the detailed Django implementation plan for **MIG-03A — Admin Authentication** in `../django-full-migration/20-prioritized-migration-roadmap.md`.

The full migration roadmap resolves two choices that were open when this package was first written:

- use Django session authentication through the same-origin Next.js BFF, with HttpOnly cookies and CSRF protection;
- use one project-wide custom Django User that supports the admin email/password identity in STEP 03A and can later support nullable mobile/OTP identity in MIG-08.

STEP 03A remains admin-only. It does not implement customer OTP or frontend business pages. It applies the minimal active/staff identity gate needed to reject anonymous and non-admin identities, but action-level Product authorization remains MIG-03B.

If the architecture audit discovers evidence that makes either selected direction unsafe, stop and return the conflict for roadmap approval instead of silently selecting a different strategy.

## Global rules

- Django is the primary and future sole backend.
- Laravel is historical/parity/rollback reference only.
- Work only in the independent Django repository.
- Do not modify Laravel or the frontend.
- Do not start MIG-03B/STEP 03B or STEP 02B.
- Do not add unrelated functionality.
- Do not stage, commit, or push during implementation until review.
- Preserve existing success/error envelopes and request-ID behavior.
- Preserve STEP 02A Product behavior while adding authentication at its boundary.
- Do not claim production readiness without executed validation.
- Do not install system infrastructure automatically.
- Keep plan records in `docs/plans/`; create an implementation record only after implementation and validation.

## Execution order

1. [Authentication architecture audit](01-auth-architecture-audit.md)
2. [Authentication strategy decision](02-auth-strategy-decision.md)
3. [Admin identity model](03-admin-identity-model.md)
4. [Authentication database boundary](04-auth-database-boundary.md)
5. [Authentication API contract](05-auth-api-contract.md)
6. [Protect existing admin APIs](06-protect-admin-apis.md)
7. [Password security](07-password-security.md)
8. [Browser, cookie, and CSRF security](08-browser-cookie-csrf-security.md)
9. [Initial admin provisioning](09-initial-admin-provisioning.md)
10. [Future RBAC boundary](10-rbac-boundary.md)
11. [Authentication tests](11-auth-tests.md)
12. [OpenAPI authentication contract](12-openapi-auth-contract.md)
13. [Authentication documentation](13-auth-documentation.md)
14. [Validation gates](14-validation-gates.md)
15. [Security review](15-security-review.md)
16. [Final report](16-final-report.md)

## Stop rule

Execute phases in order. If a phase discovers a material conflict involving identity choice, schema ownership, browser integration, security, or deployment, stop and report the evidence and recommended resolution. Do not blindly continue into dependent phases.

## Out of scope

RBAC, business roles, STEP 02B, customer authentication, public registration, MFA, social login, password recovery, frontend work, uploads, unrelated admin modules, and schema-ownership cutover.

## Deliverable

A validated STEP 03A authentication foundation and final implementation record, produced only during a separately approved implementation run.

## Next phase

Proceed to [01 - Authentication Architecture Audit](01-auth-architecture-audit.md).
