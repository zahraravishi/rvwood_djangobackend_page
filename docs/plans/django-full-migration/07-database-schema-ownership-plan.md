# Database schema ownership plan

Status: PLANNED

## Current and target state

```text
Current: Laravel migrations own PostgreSQL -> Django unmanaged mappings
Target:  Laravel migrations frozen -> Django migrations own complete schema
```

This transition is a migration-history adoption, not a table recreation. Existing production data is unknown; every table is treated as populated until a verified inventory says otherwise.

## Phase A: freeze and fingerprint

1. Declare a timestamp after which no Laravel migration may be authored or run.
2. Record deployed Laravel migration history and source commit/tag.
3. Take encrypted custom-format `pg_dump` plus schema-only dump; test restore.
4. Query `pg_catalog`/`information_schema` and fingerprint schemas, tables, columns, exact types, nullability, defaults, identity/sequences, PKs, FKs/delete actions, unique/check constraints, indexes/expressions/predicates, JSONB, timestamps, collations, and composite keys.
5. Record extensions, roles/grants, owner, database/server version, timezone, and row estimates/counts.
6. Compare actual PostgreSQL with every Laravel migration and Django model. Resolve drift explicitly; source migrations are not assumed to equal production.

## Phase B: author exact Django history

Create normal Django initial migrations for the ten business tables only after the fingerprint is accepted. They must reproduce the actual intended PostgreSQL structure, including Laravel table/column names and non-portable SQL for checks, partial indexes, composite join-table keys, and sequences where Django state alone is insufficient.

Add the approved custom User, Django framework, media, and later commerce tables through separate additive migrations. Do not map the Laravel `users` table directly to the unified target User.

Migration files must have both correct database operations and correct Django state. Use `SeparateDatabaseAndState` only when necessary and document why.

## Phase C: prove empty bootstrap

On an empty PostgreSQL database:

1. Run regular Django `migrate` without fake flags.
2. Assert complete target tables, constraints, indexes, sequences, and migration history.
3. Load deterministic fixtures through supported Django paths.
4. Run schema, API, transaction, and concurrency suites.

Exit gate: `empty PostgreSQL -> django migrate -> complete RV Wood schema` is repeatable.

## Phase D: adopt an existing database

On a restored production clone:

1. Re-run the fingerprint and data integrity report.
2. Compare each proposed initial migration's target to actual objects, including names/predicates/default expressions—not merely table existence.
3. Reconcile any drift with reviewed, non-destructive pre-adoption operations.
4. Apply new additive framework/accounts tables normally.
5. Mark only the exact legacy business initial migrations as applied with targeted `migrate <app> <initial_name> --fake` commands after signed parity evidence.
6. Run `migrate --plan`, normal `migrate`, checks, and full data verification.
7. Switch `LEGACY_SCHEMA_MANAGED` only in the approved deployment after migration history and rollback are proven.

Blind `--fake-initial` is prohibited because it tests coarse object existence and cannot prove types, constraints, indexes, or drift.

## Framework-table treatment

Laravel `cache*`, `jobs*`, `sessions`, password-reset, and `users` tables are preserved through the rollback window but are not automatically adopted as Django framework tables. Classify row usage first. Django creates its own session/auth/task-related structures. Explicit cleanup is a later retirement migration after backup and approval.

## Ownership transfer gate

Django becomes schema owner only when empty bootstrap and existing-clone adoption produce equivalent accepted fingerprints, all integrity checks pass, backup restore is timed/proven, Laravel migrations are operationally disabled, and a rollback runbook is approved.
