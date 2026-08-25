# Authentication gap

## Frontend

- Storefront customer login uses phone plus hardcoded OTP `12345`.
- User state is plain localStorage data; no cookie/token/session exists.
- Account and checkout use client-side redirect effects only.
- Logout only removes the local user object.
- Admin has no login, guard, logout, or current-user request.
- Admin identity is hardcoded and unrelated to the storefront mock user.

## Backend

- `django.contrib.auth` and related standard apps/middleware are not installed.
- No user/admin identity model exists.
- DRF authentication classes are empty; global and admin permission is `AllowAny`.
- Product create/show/PATCH are anonymous.
- No login, logout, current-user, session/token, password, provisioning, role, or permission endpoint exists.
- STEP 03A documents are plans only; candidate login/logout/me routes are not implemented.

## Exact security blockers

1. Integrating admin writes now would expose mutation to anonymous callers.
2. Frontend cannot determine whether an admin is authenticated.
3. Credential transport, BFF/proxy, cookie flags, CSRF, expiry, and revocation are undecided.
4. No backend identity persistence/provisioning exists.
5. No server/client admin route protection exists.
6. OpenAPI advertises anonymous access and no security scheme.
7. Authentication and later RBAC remain separate scopes.

## Readiness

**Authentication readiness: NOT READY.** Complete STEP 03A before wiring admin mutation UI. Customer authentication is a separate, unapproved scope.
