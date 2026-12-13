# Integrated ticket API lab (local training only)

This is the **runnable successor** to the course's separate text snippets. Original
`modules/*/lessons/*/resources/` downloads are preserved unchanged. Do not concatenate
those snippets into this app: early preview routes are intentionally replaced by
persistent, authenticated routes. This lab supplies missing account/schema/session,
migration, worker and regression-suite wiring. It is not a production deployment.

## Prerequisites and setup

First follow the [complete-project acquisition and Ubuntu venv prerequisites](../../README.md#get-the-complete-project-and-prepare-ubuntu).
After extracting or cloning, run `cd labs/ticket-api` from the repository root;
confirm this directory contains `requirements.txt`, `app/` and `alembic.ini`.
On Ubuntu 24.04, install the authorized matching `python3-venv`/`python3.12-venv`
prerequisite before the environment-creation command below; missing `ensurepip`
means environment setup failed, not that the API or PostgreSQL tests failed.

Python 3.12; a **dedicated disposable PostgreSQL 16 database** owned by your training
user, with permission to create schemas; a POSIX shell (Windows: use WSL). No hosted
identity provider, paid service, email system or production credentials are needed.
From **this directory**, not the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
. .venv/bin/activate
# Substitute your OWN local training connection, never a Studio/production URL.
export DATABASE_URL='postgresql+psycopg://USER:PASSWORD@127.0.0.1:5432/TRAINING_DB'
python -m alembic upgrade head
python -m alembic current
python -m app.local init-key
python -m app.local seed
python -m app.local seed
python -m uvicorn app.local:app --factory --host 127.0.0.1 --port 8106
```

`init-key` deliberately refuses to overwrite an existing key. It creates a local
0600 private file excluded from Git. Seeding ensures four synthetic accounts by
subject without resetting existing roles or disabled accounts. Tokens expire after
five minutes; regenerate them locally. No login, refresh endpoint, external identity
provider or signing-key rotation service is simulated as real infrastructure.
**Never expose `app.local` publicly or deploy this fixture.** Roles come from database
accounts, never from a role supplied by a request or token.

In a second terminal, activate the same environment and export DATABASE_URL. Then:

```sh
export TOKEN="$(python -m app.local token --subject alice)"
curl -i http://127.0.0.1:8106/health
curl -i http://127.0.0.1:8106/ready
curl -i -X POST http://127.0.0.1:8106/tickets \
  -H "Authorization: Bearer $TOKEN" -H 'Idempotency-Key: practice-1' \
  -H 'Content-Type: application/json' \
  --data '{"title":"Printer offline","description":"Synthetic queue issue"}'
python -m app.worker
```

Expected: health 200, readiness 200; first POST 201 with observed ticket ID; identical
POST 200 with the same ID; changed input under that key 409. Worker prints
`processed=1` then `processed=0` on a second execution if no other events are pending.
Open `/docs` for all routes. Use the returned ID rather than assuming ID 1. Requester
may create/read/comment on their own tickets; a second requester sees 404 and an empty
list. Administrator assigns an active agent; only that agent (or administrator) can
change status. Stage-4 status vocabulary is `open`, `in_progress`, `resolved`; this
supersedes early lessons' `closed` preview vocabulary. Collection responses use the
stage-4 list shape, not the stage-2 preview page object. Inputs reject overposted
ownership fields. Notifications are **database inbox rows**, not actual sent emails.

## Isolated PostgreSQL tests

```sh
export LAB_TEST_DATABASE_URL="$DATABASE_URL"
python -m pytest -q -ra
```

The suite creates a random `lab_<uuid>` schema per test, runs the real Alembic
revision there, and drops **only that schema** in teardown. It never drops a database
or truncates public tables. Still, use a disposable database, not a shared system.
No test URL means explicit SKIPs, **not database verification**. The optional
restore test also requires `LAB_TEST_RESTORE=1`, matching `pg_dump` and `pg_restore`
executables on PATH and a disposable-server role with CREATEDB. It creates and drops
only its uniquely named restore target; never point this at a shared server. Tests run through
ASGI TestClient without opening HTTP ports. Every request has a separate session;
a unit of work wraps account lookup and route writes so autobegin does not conflict
with nested `session.begin()`. The dependency exits before the response is sent,
so a deferred commit error cannot produce a false 201. A failed outbox insertion must roll back the reservation
and ticket together. PostgreSQL conflict-aware reservation serializes identical keys;
`SKIP LOCKED` workers avoid a locked event; inbox event uniqueness suppresses replay.
This provides transactional **in-app** delivery, not exactly-once external delivery.

See [LABS.md](LABS.md) for exercises, expected outcomes and solution checks. Local
verification records are in [VERIFICATION.md](VERIFICATION.md). Do not treat local
ASGI/DB checks as proof of containers, remote deployment, uptime or media completion.

For stage 7, use the [packaging and lifecycle exercise](packaging/EXERCISE.md)
and its [worked solution](packaging/SOLUTION.md).
