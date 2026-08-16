# 09 - Initial Admin Provisioning

Status: PLANNED

## Goal

Provide a secure operational method for creating the first administrator without a public registration endpoint.

## Why this phase exists

A new authentication system needs an initial identity, but bootstrap credentials must not be exposed through application APIs or committed files.

## Inputs / Existing Context

Selected identity model, Django-owned auth migrations, deployment environment, and secret-handling rules.

## Tasks

Prefer Django-native provisioning:

```bash
uv run python manage.py createsuperuser
```

Plan exact prerequisites, environment selection, interactive and approved non-interactive deployment usage, duplicate-account behavior, inactive/staff/superuser flags, password entry, audit/logging expectations, and credential rotation after handoff.

## Decisions Required

Confirm whether `createsuperuser` works unchanged or requires a minimal custom manager/command because of the selected identity model. Define who is authorized to run it operationally.

## Scope

First and subsequent administrator provisioning by trusted operators.

## Out of Scope

Admin self-registration, public invitations, emailed default passwords, committed fixtures with credentials, customer registration, and role assignment.

## Validation / Acceptance Criteria

- No registration endpoint exists.
- No real email/password/token is committed.
- Password input uses Django hashing and is not logged.
- Duplicate and invalid provisioning fail safely.
- Provisioned active identity can authenticate using the selected mechanism.

## Deliverable

Documented, repeatable, secure provisioning commands and operational cautions.

## Stop Conditions

Stop if provisioning requires bypassing the selected identity manager or storing plaintext credentials.

## Next Phase

Proceed to [10 - Future RBAC Boundary](10-rbac-boundary.md).
