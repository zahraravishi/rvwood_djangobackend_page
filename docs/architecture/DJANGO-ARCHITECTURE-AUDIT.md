# Django architecture audit

Status: CURRENT

## Verdict

**YES, AFTER THESE CORRECTIONS.**

The initial prototype proved endpoint feasibility but was not suitable as the long-term foundation. This audit replaces prototype structure without changing approved business meaning or the Product Create/Edit wire contract.

## Decision classification

| Inherited decision | Classification | Decision |
|---|---|---|
| Python 3.12, Django 5.2, DRF, uv | GOOD FOR DJANGO | Keep |
| Stable data/error envelopes and request IDs | GOOD FOR DJANGO | Keep |
| Atomic aggregate writer | GOOD FOR DJANGO | Keep, add row locking and service invariants |
| Unmanaged mappings during coexistence | ACCEPTABLE TEMPORARY MIGRATION DESIGN | Keep explicitly outside tests |
| Unauthenticated admin endpoints | ACCEPTABLE TEMPORARY MIGRATION DESIGN | Keep visible; mandatory future auth/RBAC |
| One catalog app for every concept | SHOULD BE REFACTORED FOR DJANGO | Split approved domains into catalog, inventory, projects, content |
| Single settings module and insecure fallbacks | SHOULD BE REFACTORED FOR DJANGO | Use base/local/test/production settings and fail-fast production config |
| One serializer containing parsing, queries, projection, and output | SHOULD BE REFACTORED FOR DJANGO | Separate input/output serializers and aggregate validators |
| Function views returning JsonResponse | SHOULD BE REFACTORED FOR DJANGO | Use DRF APIViews and Response |
| Silent readiness failures and ineffective catch-all middleware | SHOULD BE REFACTORED FOR DJANGO | Log safe failures and handle unknown DRF exceptions centrally |
| sys.argv test detection | SHOULD NOT BE CARRIED FORWARD | Use explicit test settings |
| len(str(value)) JSON limits | SHOULD NOT BE CARRIED FORWARD | Use recursive depth/node/key/byte bounds |
| Global mypy attr-defined suppression | SHOULD NOT BE CARRIED FORWARD | Keep strict typing with narrow exceptions |
| Laravel as permanent schema owner | SHOULD NOT BE CARRIED FORWARD | Use documented future ownership cutover |

## Boundaries

No STEP 2B, authentication, RBAC, upload transport, new business workflow, frontend change, Laravel edit, database migration, or production cutover belongs to this audit.
