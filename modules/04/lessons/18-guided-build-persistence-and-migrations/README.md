# 18. Guided build: Persistence and migrations

[Course index](../../../../README.md)

## Learning objective

Persist ticket and comment operations with migrations and seeded data.

## Materials

For the integrated successor, see the [runnable lab and stage checks](../../../../labs/ticket-api/LABS.md). The original handouts below remain lesson-specific.

- [Persistence build files](resources/01-Persistence-build-files.txt) — Complete small-project reference files for a fresh PostgreSQL training database. If the course project already has a migration for these tables, retain its revision history rather than installing the sample initial revision.
- [Local migration, seed, and API commands](resources/02-Local-migration-seed-and-API-commands.txt) — Run the schema and seed steps, then check ticket and comment persistence with actual returned identifiers.

## Check your understanding

Tickets and comments now persist through a repeatable schema setup.

## Next lesson

Next, force a transaction failure and inspect the database for partial changes.
