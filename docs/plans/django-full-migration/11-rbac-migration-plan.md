# RBAC migration plan

Status: PLANNED

This document defines **MIG-03B**. MIG-03A/STEP 03A establishes identity and session authentication; MIG-03B adds only the minimum authorization needed to decide which admin actions that identity may perform. It must not change login, logout, session, cookie, CSRF, or password behavior.

## Current state

No routed Laravel or Django endpoint enforces authorization. Laravel FormRequests authorize everyone; Django AdminAPIView uses `AllowAny`. Frontend route navigation is not a security boundary.

## Minimal target model

- `is_active`: identity may authenticate.
- `is_staff`: identity may enter the admin boundary.
- `is_superuser`: audited break-glass/full permission, not routine role assignment.
- Django model/custom permissions: actions on resources.
- Django Groups: operational role bundles.
- Object ownership checks: customer-owned profile/address/cart/order resources.

An initial minimal assignment may use:

| Group | Initial permissions |
|---|---|
| Catalog Manager | view/add/change Product, Category, Variant, Inventory, ProductImage/Media; publication permission may be separate |
| Order Operator | Introduced only with orders; view/process approved order/payment states, no catalog administration by default |

The named group is only a native Django permission bundle, not a new role model. Do not introduce an enterprise policy engine, arbitrary scopes, organizational hierarchy, or a separate role schema until an actual requirement exists.

## Enforcement order

1. Install identity/session authentication.
2. Change the common admin API boundary to require active staff.
3. Add action permissions per endpoint; `me` returns stable permission identifiers.
4. Add ownership query scoping and object checks to customer APIs.
5. Hide/disable frontend controls for usability, while backend remains authoritative.
6. Record permission-denied events with request/user/action/resource identifiers, not sensitive payloads.

## Initial action map

| Endpoint capability | Required policy |
|---|---|
| Admin Product GET/list | `catalog.view_product` |
| Product create | `catalog.add_product` plus nested resource permissions by approved policy |
| Product PATCH | `catalog.change_product` |
| Publish/unpublish | explicit `catalog.publish_product` custom permission |
| Category management | category view/add/change permissions |
| Media upload/delete | media add/delete permissions |
| Customer profile/address/cart/order | authenticated owner; support override only through a named staff permission |

## Tests and gates

Test anonymous 401, authenticated non-staff 403, inactive rejection, each group allow/deny matrix, missing individual permission, superuser, cross-customer object denial without existence leaks, frontend guarded navigation, and permission changes during an existing session. No admin endpoint can remain `AllowAny` at cutover.
