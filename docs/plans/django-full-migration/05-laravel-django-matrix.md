# Laravel to Django capability matrix

Status: PLANNED

| Capability | Laravel | Django | Frontend consumer | Data store | Status | Required action |
|---|---|---|---|---|---|---|
| Liveness | Implemented | Implemented | None | None | MIGRATED | Runtime healthcheck validation |
| Readiness | DB/cache/config checks | DB/cache checks; prod config fail-fast | None | PG/Redis | PARTIAL | Define authoritative dependency response and exercise real services |
| Ping | Implemented | Implemented | None | None | MIGRATED | Preserve Django contract |
| Product create | Implemented, anonymous | Implemented, anonymous | No page/client | PG | PARTIAL | Auth, PG parity, admin UI, cutover |
| Product show by ID | Implemented, anonymous | Implemented, anonymous | No page/client | PG | PARTIAL | Same gates as create |
| Product PATCH | Implemented, anonymous | Implemented with stronger locks | No page/client | PG | PARTIAL | Contract/PG concurrency proof and UI |
| Product list/search/filter/sort | No routed API | Missing | Static shop/admin links | Static files | DJANGO ONLY | Design public/admin query contracts |
| Category management/read | Unrouted scaffolding/models | Models only | Static categories/admin link | PG/static | NOT MIGRATED | Django APIs and UI |
| Variants | Nested Product only | Nested Product only | Static single-product representation | PG | PARTIAL | Admin aggregate UI/public projection |
| Inventory | Nested Product only | Nested Product only | Local/static availability | PG | PARTIAL | Define availability/admin operations and concurrency |
| Image metadata | Nested Product only | Nested Product only | Static paths | PG/static | PARTIAL | Migrate to media asset references |
| Binary upload/storage | Config only | Missing | Design reference file picker | Filesystem | NOT MIGRATED | Django upload/storage lifecycle |
| Projects | Models/seeders, no API | Models only | Static projects | PG/static | PARTIAL MODEL | Public/admin APIs |
| Blog/content | Model/seeders, no API | Model only | Static posts | PG/static | PARTIAL MODEL | Public/admin APIs |
| Admin authentication | Framework config/table only | Missing | No real admin login/guard | PG/Redis | NOT MIGRATED | Unified User, session endpoints, guard |
| Customer OTP | Historical docs/config only | Missing | Hardcoded OTP UI | localStorage | DJANGO ONLY | Provider abstraction and OTP flow |
| RBAC | No routed enforcement | `AllowAny` | No guards | PG | NOT MIGRATED | Staff boundary/groups/permissions |
| Sessions | Config/table only, unused | Missing | Mock state | Redis/PG | REDESIGN | Django cached DB sessions |
| Cache | Redis config/readiness | Redis cache/readiness | None | Redis | PARTIAL | Namespaces and remove Laravel dependency |
| Background jobs | Worker/tables, no app jobs | Missing | None | Redis/PG | RETIRE / DEFER | Add a Django background runtime only when a concrete async requirement is approved |
| Cart/favorites | No API | Missing | localStorage UI | localStorage | DJANGO ONLY | PostgreSQL APIs and guest merge |
| Orders/checkout/payment | Config/docs only | Missing | Mock UI | local state | DJANGO ONLY | Implement after catalog/customer foundations |
| Contact/newsletter | No API | Missing | localStorage | localStorage | DJANGO ONLY | Submission APIs and retention/abuse controls |

## Interpretation

Only the small routed Laravel surface can be called migration parity. Public storefront and commerce are approved final scope but are new Django work. They must not be reported as “missing Laravel ports” or used to delay retiring Laravel routes that have already been replaced.
