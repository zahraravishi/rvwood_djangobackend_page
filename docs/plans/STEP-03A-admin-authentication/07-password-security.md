# 07 - Password Security

Status: PLANNED

## Goal

Use Django-native password security and define safe credential failure behavior.

## Why this phase exists

Authentication must resist password disclosure, enumeration, logging leaks, and unsafe custom cryptography.

## Inputs / Existing Context

Selected identity model, auth strategy, endpoint contract, production settings, logging, and exception normalization.

## Tasks

Plan and review:

- Django password hashing APIs; never store or compare plaintext passwords.
- Applicable Django password validators.
- Password handling during provisioning and authentication.
- Inactive-account rejection.
- Equivalent handling for unknown accounts and incorrect passwords.
- Constant-enough application flow to avoid obvious enumeration differences.
- Credential, token, session, header, body, and exception logging rules.
- Safe error messages and internal diagnostic boundaries.
- Test fixtures that never resemble production credentials.

## Decisions Required

Record validator policy, login failure message/status, inactive-account external behavior, and any rehash-on-login behavior provided by Django.

## Scope

Password authentication and credential-handling safety.

## Out of Scope

Custom hashing, password recovery, password change, breach-password services, MFA, and credential rotation workflows unless separately approved.

## Validation / Acceptance Criteria

- Django hashers and `check_password`/authentication APIs are used.
- No custom password hashing exists.
- Passwords and secrets never enter responses or logs.
- Unknown, incorrect, and inactive failures do not disclose account existence.
- Tests cover all failure paths.

## Deliverable

A password-security checklist and implementation requirements.

## Stop Conditions

Stop if the selected identity/authentication backend bypasses Django's supported password framework.

## Next Phase

Proceed to [08 - Browser, Cookie, and CSRF Security](08-browser-cookie-csrf-security.md).
