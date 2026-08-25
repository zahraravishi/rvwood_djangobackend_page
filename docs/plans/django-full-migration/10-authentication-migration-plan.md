# Authentication migration plan

Status: PLANNED

## Current gap

Laravel has a User model/framework tables and auth configuration but no auth routes or protected Product route. Django omits auth/contenttypes/sessions and sets the shared admin API base to no authentication plus `AllowAny`. The frontend uses a hardcoded OTP and local mock user. There is no identity state to preserve as an active login session.

## MIG-03A target identity

Create a custom Django `accounts.User` before any Django auth migrations are applied:

- `BigAutoField` primary key;
- nullable, case-insensitively unique normalized email;
- nullable, unique normalized Iranian mobile;
- database/application constraint requiring at least one identifier;
- display/name fields, password hash, `is_active`, `is_staff`, `is_superuser`, `last_login`, timestamps;
- nullable unique `legacy_laravel_user_id` for traceability, not identity;
- admin accounts use a usable password; OTP-only customers default to unusable password.

Identity and authorization remain separate. MIG-03A answers who the administrator is and applies only the minimal active/staff identity gate needed to exclude anonymous/non-admin identities. MIG-03B decides what authenticated administrators may do. A mobile number does not imply customer permissions; staff flags do not replace action permissions.

## Browser/session architecture

Use Django session authentication through a same-origin Next.js BFF. Browser JavaScript never stores access/refresh tokens. Session cookie is HttpOnly, Secure in production, SameSite=Lax by default, narrowly scoped, and rotated at login. Use Django `cached_db` sessions: PostgreSQL authoritative, Redis acceleration.

All unsafe requests require CSRF. The BFF forwards the CSRF token/header and cookies intentionally; proxy trust, host/origin lists, TLS termination, cookie domain/path, and cache bypass are deployment contracts. Login, OTP verify, and logout also receive explicit CSRF decisions/tests.

## Admin lifecycle

| Method/path | Contract |
|---|---|
| `POST /api/v1/admin/auth/login` | email/password; rotate session; reject inactive/non-staff; generic invalid-credential response |
| `POST /api/v1/admin/auth/logout` | authenticated or idempotent; flush current session |
| `GET /api/v1/admin/auth/me` | authenticated identity and active/staff state; action permissions belong to MIG-03B |

Provision the first superuser through an auditable one-time management command or deployment secret workflow. Never seed a known production password.

## Customer OTP lifecycle

| Method/path | Contract |
|---|---|
| `POST /api/v1/auth/otp/request` | normalized mobile; generic response; delivery correlation, no code disclosure |
| `POST /api/v1/auth/otp/verify` | mobile, code/challenge; one-time consume; rotate session; create/activate customer per policy |
| `POST /api/v1/auth/logout` | flush session |
| `GET/PATCH /api/v1/me` | authenticated profile |

Planning defaults: five-minute code lifetime, maximum five verification attempts, 60-second resend interval, five requests per mobile and 20 per IP per hour. Confirm product/security requirements before implementation. Store only a keyed hash of OTP codes, constant-time compare, single-use atomic consume, and minimal audit data. Delivery uses a provider interface. MIG-08 must decide whether delivery needs a background runtime; Celery is not assumed or required by MIG-02/MIG-03A.

## Legacy Laravel users

Fingerprint and export Laravel users without exposing password hashes in ordinary logs/docs. Classify actual rows. Preserve source IDs via `legacy_laravel_user_id`. Import only reviewed identities, initially inactive unless a verified migration policy exists. Do not import remember tokens, sessions, password reset tokens, or assume Laravel hashes/login semantics. Use explicit password reset/activation for admin accounts.

## Security controls

- Django password validators and modern configured hasher; rehash on login.
- Generic credential/OTP responses to limit account enumeration.
- Per-account/IP login throttling and security logs without secrets.
- Session fixation, expiry, revocation, concurrent-session policy, inactive-user enforcement.
- Explicit trusted origins/hosts and request-ID correlation.
- 401 for unauthenticated and 403 for authenticated-but-forbidden consistently.

## Relationship to the detailed STEP 03A plan

`docs/plans/STEP-03A-admin-authentication/` is the detailed Django implementation plan for MIG-03A. Its boundary is intentionally admin authentication only. The full migration roadmap resolves its previously open decisions as follows:

| STEP 03A topic | Earlier state | MIG-03A direction |
|---|---|---|
| Authentication mechanism | Comparison/selection still open | Django session authentication through the same-origin Next.js BFF |
| Identity model | Built-in/custom/dedicated evaluation open | One project-wide custom Django User; MIG-03A uses email/password admin identity, later MIG-08 may use nullable mobile/OTP |
| Anonymous Product access | Must be blocked, minimal gate undecided | Require authenticated, active staff identity in MIG-03A |
| Authorization | Explicitly deferred | Remains deferred to MIG-03B; no action permission matrix in MIG-03A |
| Frontend | Out of STEP 03A implementation scope | BFF/browser contract is specified and testable; the first major business UI remains MIG-05 |

If repository/deployment evidence invalidates the selected session/BFF or custom-User direction, STEP 03A must stop and return the conflict for roadmap approval; it must not silently choose a different architecture.

## MIG-03A exit gates

Auth migrations run safely against the transitional schema boundary; admin login/logout/me API tests pass; real Redis session behavior and cache loss pass; CSRF/BFF contract tests pass; all admin Product routes reject anonymous and non-staff identities; logout/revocation/inactive tests pass; OpenAPI describes cookies and CSRF. Action-level Product permissions are a separate MIG-03B gate.
