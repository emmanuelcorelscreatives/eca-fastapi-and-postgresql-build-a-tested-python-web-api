# Verification scope

On 2026-12-07, the integrated lab passed **18 tests with no skips** using
Python 3.12.3, PostgreSQL 16.15, the pinned Python requirements, and the
optional restore case enabled. PostgreSQL ran as an unprivileged process
with a private Unix socket and no TCP listener. HTTP requests used ASGI
TestClient, not a shared HTTP port. The ephemeral database was stopped after
verification.

- Contract checks covered public response shape, OpenAPI bearer declaration,
  invalid bodies/query bounds, and unknown-ticket behavior.
- Local credentials and database-backed role checks covered missing, expired,
  wrong issuer/audience, malformed subject, modified signature, inactive and
  unknown accounts; assignment, scoped visibility and comments were verified.
- Real PostgreSQL checks covered same-key concurrency, changed-input 409,
  separate requester scopes, failure both at flush and at commit, row locking,
  worker interruption rollback, and inbox deduplication on replay.
- Diagnostics checked request-ID correlation and exclusion of credentials and
  payload; the dependency override test proved one replacement session per request.
- Logical backup/restore used `pg_dump` and `pg_restore` into a fresh database.
  It checked revision, counts and ticket/event/inbox identities against source.

A separate CLI smoke check reached Alembic `0001 (head)` with no pending
migration operations, seeded twice, minted a local bearer token, created a
ticket (201), and retrieved it through a new app instance. Two worker CLI
runs returned `processed=1` then `processed=0`.

No live provider, browser session, container image, Compose run, remote target,
production deployment, external delivery or process-kill rehearsal was verified.


## Stage-7 companion, successor batch

Lessons 38–43 now have a packaging/lifecycle exercise, worked solution,
deny-by-default Docker context and package-only Dockerfile. No Docker engine,
image build, Compose, HTTP listener or deployment was used. The example's
runtime default is an import probe, not the local auth fixture server.

After fresh baseline/ownership, no-live, source-receipt, private directory
permission, RAM and disk checks, the new `packaging/replay.py` passed in the
existing private no-TCP PostgreSQL sandbox and previously verified pinned venv:
revision 0001 head, no pending migration operations, repeated seed kept four
accounts, health/readiness 200, create/replay/conflict 201/200/409, and a new
app instance read the persisted ticket. Worker runs returned 1 then 0. The
uniquely allocated replay database and temporary signing key were removed;
private PostgreSQL was stopped. No full 18-test rerun was performed: app,
migration, dependency pins and original tests remain byte-identical to the
accepted baseline. Their prior receipts are reused, not relabeled as new tests.
At that batch boundary, clean wheelhouse installation, a second independent
environment, actual outage, Uvicorn signals, container build/runtime and deployment
had not been run.

## Stage-7 isolated lifecycle verification

In a later bounded check, one ASGI TestClient context stayed open across a real
stop and restart of an exclusively allocated PostgreSQL 16.15 child. The passing
run used a private mount/network namespace, an unprivileged DB owner, explicit
no-TCP settings on both starts, and a private Unix socket. No HTTP listener ran.

| Phase | Observed |
|---|---|
| Available | `/health` 200, `/ready` 200 `{"status":"ready"}`, ticket creation 201. |
| Own PostgreSQL child stopped | `/health` 200; `/ready` 503 `{"detail":"Database unavailable"}`. Ticket read 500 (observed, not a documented contract). |
| Same database restored, same app | `/ready` 200; authenticated retrieval of the original ticket 200. |
| Normal ASGI context exit | Spy wrapped the real `engine.dispose`: zero calls in the live context, exactly one on exit. |

An earlier attempt established the outage but failed to restart: `pg_ctl start`
did not inherit the no-TCP options and its attempted loopback bind failed. The
negative was retained. The passing retry explicitly reapplied socket options and
used a separate network namespace. No successful TCP bind occurred in either run.

Application code, pinned dependencies, migrations and original tests were not
changed or rerun. This does not establish Uvicorn signal handling, active-request
drain timing, container startup/restart behavior or deployment readiness.

## Stage-5 offline companion (lessons 26–31)

Nine focused cases passed with the cached pinned Python environment and network
isolation. They exercised factory-local hints, the saved worker scaffold with
fake leases, request scope and replay, transaction rollback and inbox deduplication
in in-memory SQLite, the saved retry helper with mocked HTTP/deadlines, and the
seven checkpoint counts from the duplicate-effect review. No DB service, HTTP
listener, or provider ran. Earlier API and lifecycle tests were not rerun. These
results apply to the offline companion, not to PostgreSQL concurrency, a live
process crash, or an external delivery guarantee.
