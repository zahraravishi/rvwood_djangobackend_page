# Django implementation records

These records describe the Django backend as an independent RV Wood implementation.

## Status markers

- **CURRENT**: the record describes the active implementation.
- **SUPERSEDED**: a newer record replaces the architecture or behavior.
- **HISTORICAL**: migration context only; it must not direct current implementation.

Read the architecture reference first, then the relevant STEP record and source code. Source code, the generated OpenAPI contract, and actually executed tests are the final truth when documentation disagrees. Update the affected record in the same change as behavior.

## Current records

- [STEP 00 - Platform Foundation](STEP-00-platform-foundation.md)
- [STEP 01 - Domain Model](STEP-01-domain-model.md)
- [STEP 02A - Product Create/Edit API](STEP-02A-product-create-edit-api.md)

## Architecture references

- [Django architecture](../architecture/DJANGO-ARCHITECTURE.md)
- [Django infrastructure](../architecture/DJANGO-INFRASTRUCTURE.md)
- [Architecture audit](../architecture/DJANGO-ARCHITECTURE-AUDIT.md)

The repository-level Laravel migration note remains historical parity context and does not override the Django architecture.
