FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 27: Durable work boundary
Resource: durable_demo.sql
Purpose: Run the PostgreSQL handoff demonstration one section at a time in psql, using a training database.

Connect with psql using a standard PostgreSQL connection string, for example: psql "$DATABASE_URL"
Run each numbered section separately, in order. Keep the same psql session for the claim-token variables. Use a training database: the first section creates tables in the durable_demo schema.

1. Create the isolated demonstration tables.
CREATE SCHEMA IF NOT EXISTS durable_demo;
CREATE TABLE durable_demo.tickets (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    subject text NOT NULL
);
CREATE TABLE durable_demo.notification_jobs (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticket_id bigint NOT NULL REFERENCES durable_demo.tickets(id),
    kind text NOT NULL,
    state text NOT NULL DEFAULT 'pending'
        CHECK (state IN ('pending', 'leased', 'done')),
    leased_until timestamptz,
    claim_token uuid
);

2. Commit the ticket and job together.
BEGIN;
WITH created AS (
    INSERT INTO durable_demo.tickets (subject)
    VALUES ('Printer offline')
    RETURNING id
)
INSERT INTO durable_demo.notification_jobs (ticket_id, kind)
SELECT id, 'ticket_created' FROM created
RETURNING id, ticket_id, state;
COMMIT;
SELECT id, ticket_id, kind, state
FROM durable_demo.notification_jobs ORDER BY id;

3. First worker: claim one job. In psql, enter the \gset line without a preceding semicolon; it executes the preceding query and saves its returned columns as psql variables.
BEGIN;
WITH picked AS (
    SELECT id FROM durable_demo.notification_jobs
    WHERE state = 'pending'
       OR (state = 'leased' AND leased_until < clock_timestamp())
    ORDER BY id
    FOR UPDATE SKIP LOCKED
    LIMIT 1
)
UPDATE durable_demo.notification_jobs AS j
SET state = 'leased',
    leased_until = clock_timestamp() + interval '2 minutes',
    claim_token = gen_random_uuid()
FROM picked
WHERE j.id = picked.id
RETURNING j.id AS job_id, j.ticket_id, j.claim_token
\gset
COMMIT;
SELECT :'job_id' AS job_id, :'claim_token' AS claim_token;

4. Simulate an expired lease after the first worker stops, before any provider call. This manual update is only for the demonstration.
UPDATE durable_demo.notification_jobs
SET leased_until = clock_timestamp() - interval '1 second'
WHERE id = :'job_id'
  AND claim_token = :'claim_token'::uuid
  AND state = 'leased';
SELECT id, state, leased_until
FROM durable_demo.notification_jobs WHERE id = :'job_id';

5. Replacement worker: reclaim the available job. The psql variables receive this new claim's values.
BEGIN;
WITH picked AS (
    SELECT id FROM durable_demo.notification_jobs
    WHERE state = 'pending'
       OR (state = 'leased' AND leased_until < clock_timestamp())
    ORDER BY id
    FOR UPDATE SKIP LOCKED
    LIMIT 1
)
UPDATE durable_demo.notification_jobs AS j
SET state = 'leased',
    leased_until = clock_timestamp() + interval '2 minutes',
    claim_token = gen_random_uuid()
FROM picked
WHERE j.id = picked.id
RETURNING j.id AS job_id, j.ticket_id, j.claim_token
\gset
COMMIT;
SELECT :'job_id' AS job_id, :'claim_token' AS claim_token;

6. Simulate a successful provider call, then acknowledge this claim. Run this section before its two-minute lease expires.
SELECT 'SIMULATED SEND for ticket ' || ticket_id AS simulated_provider_call
FROM durable_demo.notification_jobs
WHERE id = :'job_id' AND claim_token = :'claim_token'::uuid;
UPDATE durable_demo.notification_jobs
SET state = 'done', leased_until = NULL, claim_token = NULL
WHERE id = :'job_id'
  AND claim_token = :'claim_token'::uuid
  AND state = 'leased'
  AND leased_until > clock_timestamp()
RETURNING id, state;
SELECT id, ticket_id, kind, state, leased_until, claim_token
FROM durable_demo.notification_jobs ORDER BY id;

If the acknowledgement returns no row because the lease expired while you were reading, do not treat the job as complete. You can repeat section 5 to obtain a new claim, then repeat section 6 within that lease. Optional cleanup in a training database: DROP SCHEMA durable_demo CASCADE;

Verified course plan date: 2026-11-03