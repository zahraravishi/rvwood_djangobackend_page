# PostgreSQL data safety plan

Status: PLANNED

## Required environments

- A production-like cloned development database with scrubbed access as required.
- A disposable PostgreSQL integration database created from empty migrations.
- A disposable restore database created from the protected snapshot.
- No schema-adoption experiment against the only copy of real data.

SQLite remains useful for fast domain tests but is not evidence for schema cutover.

## Backup and restore gate

Before schema work, capture database identity, WAL/backup policy, encrypted custom-format dump, schema dump, migration-history exports, and object inventory. Restore to a disposable server and record restore duration, checksum, row counts, and application checks. A backup without a successful restore is not a gate pass.

## Data verification report

Run before and after each adoption rehearsal and final change:

- exact row counts per table and stable grouped checksums;
- min/max IDs and sequence/identity next values greater than existing maxima;
- orphan checks for every FK and join table;
- duplicate/invalid slugs, SKUs, image paths, emails, and mobile numbers;
- exactly one valid default variant where required;
- at most one Product primary image and valid variant/image ownership;
- inventory `0 <= reserved_quantity <= quantity` unless the approved backorder rule differs;
- valid product/category, product/project, project/image relationships;
- enum values within target choices;
- integer-Toman price/compare-at ordering and no numeric truncation;
- timestamp timezone/precision and created/updated ordering;
- JSONB type, depth, and semantic compatibility;
- constraint/index definitions and query-plan use for critical queries.

Any existing invalid row gets a reviewed remediation record; code must not silently coerce it.

## Transaction and concurrency validation

On PostgreSQL, test Product create/PATCH rollback, duplicate SKU/slug/path races, competing default variants/primary images, inventory reservation/update races, deadlock/timeout behavior, and lock scope. Later commerce tests cover idempotent checkout/payment callbacks and oversell prevention.

Collect locks, statements, errors, and final rows. Tests must prove invariants, not merely response codes.

## Deployment safety

- Prefer additive migrations and short metadata operations.
- Measure locks on a production-size clone.
- Set/record statement and lock timeouts appropriate to each operation.
- Build large indexes concurrently when supported and account for Django atomicity.
- Separate data backfill from constraint validation where scale requires it.
- Never drop legacy framework tables during ownership adoption.

## Rollback layers

1. Before write cutover: stop, restore previous app routing, and leave data untouched.
2. After additive migration: roll back application; retain backward-compatible columns/tables.
3. After an irreversible/data-transforming step: restore snapshot only under an incident decision, otherwise forward-fix from the preserved source values.
4. After Django-only commerce writes: never route those writes to Laravel; roll back to the prior Django release or forward-fix.

## Acceptance evidence

An ownership or write cutover requires stored fingerprints, command/version manifest, test output, before/after integrity reports, restore result, performance/lock report, sign-off, and the exact rollback trigger/owner.
