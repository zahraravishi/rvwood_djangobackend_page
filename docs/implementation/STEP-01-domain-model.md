# STEP 01 — Domain Model

Status: CURRENT

## Goal

Represent the approved RV Wood schema naturally in Django without changing its business meaning or taking destructive schema ownership.

## Scope

Product, Category, ProductVariant, Inventory, ProductImage, Project, ProjectImage, BlogPost, CategoryProduct, ProductProject, shared publication status, and existing constraints.

## Out of Scope

Domain CRUD APIs, quotes, orders, customers, uploads, discounts, reviews, reports, and schema ownership cutover.

## Business Decisions

SKU and integer-Toman price belong to ProductVariant. Inventory is one-to-one with a variant. Quote-required variants may have null price. Products support ready-made/made-to-order and custom dimensions. JSON remains bounded JSON, not EAV. Default variant and primary-image rules remain database-backed.

## Django Architecture Decisions

Catalog, inventory, projects, and content are separate installed apps. Relationships use ForeignKey, OneToOneField, ManyToMany through models, and Django 5.2 composite primary keys. PublicationStatus is shared by core.

## Database Impact / Ownership

No database change. All mappings use exact existing table names and are unmanaged outside explicit tests.

**CURRENT:** Laravel-created schema, Django mapping.

**TARGET:** fully verified Django initial migrations and Django-only schema ownership after the documented PostgreSQL clone/fingerprint process.

## API Endpoints

None added by STEP 01.

## Validation Rules

Model metadata represents pricing-unit, price ordering, dimension-unit, inventory bounds, one-default, one-primary, unique path, and relationship constraints. API validation remains responsible for useful pre-database errors.

## Security Status

No direct endpoints are introduced.

## Files Created / Modified

- `apps/catalog/models.py`
- `apps/inventory/`
- `apps/projects/`
- `apps/content/`
- `apps/core/models.py`, `apps/core/enums.py`, `apps/core/db.py`
- `tests/domain/test_models.py`, `tests/schema/test_schema.py`

## Tests

SQLite verifies all approved tables, ownership relationships, money field placement, and constraint metadata.

## Known Limitations

SQLite does not prove PostgreSQL JSONB, timestamptz, enum/check, partial-index, sequence, or concurrency behavior.

## Deferred Work

Django migration baseline and schema ownership transfer, plus all APIs for projects/content/inventory management.

## Debugging Map

- Catalog: `apps/catalog/models.py`
- Inventory: `apps/inventory/models.py`
- Projects: `apps/projects/models.py`
- Content: `apps/content/models.py`
- Ownership router: `apps/core/db.py`

## PostgreSQL Validation Status

Not executed. Validate exact types/defaults/checks/indexes/FKs/composite keys/sequences on a PostgreSQL clone before ownership transfer.
