# L38–43 saved-command reconciliation and learner route

This is a continuation of the [exercise](EXERCISE.md) and [solution](SOLUTION.md),
not a second packaging curriculum. Read the six saved lesson pages in order.
Original downloads remain intact. The native objectives include an actual image,
PostgreSQL startup/migration, process shutdown and training deployment. Those
objectives are **not completed by static inspection or a standalone Python probe**.

## Complete offline setup and exact L39 input

Use Python 3.12 with the **existing** pinned environment from
`../requirements.txt`. No install/update, Docker command, database, Uvicorn, or
external target is needed or authorized for this route. If dependencies are
missing, record SETUP NOT RUN. From repository root:

```sh
python -m pytest -q -p no:cacheprovider labs/ticket-api/packaging/test_lesson39_config.py
```

`config_probe.py` is the exact Python block from saved L39 resource 01, extracted
without its surrounding filenames/Compose text. Tests use only temporary private
files, environment variables and `runpy`; no URL is passed to an engine/connector.
To work the probe manually, use the existing Python interpreter in an empty
private scratch directory. Locate the probe by an absolute path first:

```sh
# Do not type a live credential. This file is disposable synthetic input.
umask 077
mkdir local-secrets
printf '%s' 'local-demo-only' > local-secrets/db_password
export APP_ENV=local DATABASE_HOST=db DATABASE_USER=ticket_app DATABASE_NAME=tickets
export DATABASE_PASSWORD_FILE="$PWD/local-secrets/db_password"
python /absolute/path/to/labs/ticket-api/packaging/config_probe.py
```

Expected exact report:
`environment=local; host=db; secret_read=yes; database_url=constructed (not printed)`.
`db` is only text in this check; there is no DNS request or database connection.
Don't print the constructed URL. Delete only your scratch fixture when finished.
The file must have **no trailing newline**, as the saved instructions specify:
`printf` above is intentional. The original probe preserves whitespace instead of
stripping it; adding a newline changes the encoded password to include `%0A`.

Exercise: change the synthetic password to contain `:@/%?#` and a non-ASCII
character. Predict whether URL parsing can recover it; then try an empty file,
missing file, and unset APP_ENV separately. Worked checks observe encoded input
round-trip; `ValueError` for empty input; `FileNotFoundError` for missing path;
`KeyError` for missing APP_ENV, all before any success report. Don't call these
DB authentication tests. File access at a real container UID remains untested.

## Exact handout-to-repository command ledger

| Saved resource/command | Actual mismatch and worked correction | What is and is not established |
|---|---|---|
| L38/01 Dockerfile and L38/02 `docker build … .` | Saved root Dockerfile launches `app.main:app`, which does not exist here. The repository exemplar is `packaging/Dockerfile` with **lab-root context**, not repo root or packaging directory. Conditional build syntax is `docker build -f packaging/Dockerfile -t ticket-api:lesson38 .` from `labs/ticket-api`; **do not execute in this offline task**. | Static COPY/User/default-command review only. Import-probe default is intentional; it is not a running API image. No build, layer, installed wheel, final UID execution or measured minimal-size result. |
| L39/01 and /02 environment + secrets | Compose interpolation (`--env-file local.env`) is distinct from process environment. The standalone probe consumes APP_ENV, DATABASE_HOST/NAME/USER/PASSWORD_FILE; the integrated app consumes DATABASE_URL and does not read those individual fields or a secret file. | New exact-probe offline checks cover encoding and missing inputs. They do not establish Compose interpolation, secret mounting, permission/access behavior or authentication. |
| L40/01 `depends_on` healthy DB → completed migration | DB `pg_isready` is reachability, not schema revision. Keep migration tied to the same artifact/DB as API. `app.main:app` needs a genuine configured runtime factory/entrypoint before this graph can launch the current app. | A successfully completed **old** migration job is not proof the new release's head was applied. No real dependency graph execution. |
| L41/01 async lifespan and async ready snippets | They import `app.db.engine` (absent) and await async engine operations. Current engine is synchronous, supplied to `create_app(engine, verifier)`; do not paste `await engine.dispose()` into it. Actual probes are `/health` and `/ready`, not `/health/live` and `/health/ready`. | Existing same-app private outage and normal-ASGI disposal receipt retained, not rerun. No real Uvicorn Ctrl+C, SIGTERM, graceful timeout or expected application_stopped log evidence. |
| L42/01 Compose + /02 run sequence | Native Compose has PostgreSQL17; earlier local DB evidence is PostgreSQL16. API depends only on DB; migration has a maintenance profile. Safety depends on the documented **operator sequence**, not an API→migration edge. `run --rm migrate` must exit 0 before `up --no-deps api`; failed prior steps mean HOLD, not “continue anyway”. | No PostgreSQL17/container compatibility inferred from PG16. Provided sequence is conditional on an authorized training environment and correct runtime entrypoint; neither is supplied/verified here. |
| L42 remote Docker context/SSH forward | A second local env file is not a remote training machine. The current fixture `app.local:app --factory` has test-key issuance, not production identity. Do not use it to satisfy deployment. | Remote host, access/secrets, verified artifact, real verifier and teardown agreement are unresolved native prerequisites. No remote context/SSH commands run. |
| L43/01 healthcheck correction | Worksheet assumes an API healthcheck, but saved L42 Compose has **no api.healthcheck**. There is no existing API health setting to claim was corrected. Model proposed readiness healthcheck separately from observed state. | A readiness response isn't Docker health status. Probe timing and health status require a real container run; not demonstrated by ASGI. |

## Worked migration and configuration review (no execution)

Inputs: the exact artifact under review, its migration head (`0001` currently),
and separate LOCAL/TRAINING settings with their own DB, secret and state. Read
`alembic.ini`, `alembic/env.py`, `versions/0001_initial.py`, `app/db.py` and
`app/local.py`. For a real training environment these are not enough: obtain a
runtime verifier and approved configuration source; never promote fixture tokens.

Exercise: DB is healthy, migration for the current artifact failed, old migration
job succeeded last week, and liveness is green. Can API startup proceed?
**Solution: no.** Require the same release's migration success and head readback
on the intended DB before starting that release. Changing only Compose profile,
using `--no-deps`, or a `/health` response does not supply this proof. Startup order
also doesn't prevent every later failure; readiness must continue to reflect the
current dependency. `SELECT 1` doesn't prove tables or migration heads exist.

For the native path only, separate evidence rows for config validation, successful
build + exact image ID, non-root process identity, migration exit/head, documented
API operation, readiness and actual runtime. The old `app.main:app` launch is not
a runnable correction; don't silently replace it with the private identity fixture.
An image rebuild, new deployment or stage gate is NOT RUN until the actual native
steps are authorized and observed. Do not edit original migrations/history merely
to obtain a green review worksheet.

## L43 worked evidence card

- Version: record actual artifact/image; a repo commit alone is not a running image.
- Documented operation in current API: POST /tickets requires valid local identity,
  `Idempotency-Key`, nonblank title and description. First/repeat/changed body are
  expected 201/200/409. These are prior API evidence, **not new runs in this batch**.
- Actual route/body mapping: `/health` → 200 `{"status":"ok"}`;
  `/ready` → 200 `{"status":"ready"}` or 503
  `{"detail":"Database unavailable"}`. Saved L41 uses different bodies; do not
  copy its checklist literally onto this API.
- Prior isolated outage observation: ready503, health200, ticket read500; restoration
  ready200/persisted read200 in same app. No new outage or process test here.
- Proposed container readiness check should select `/ready`, while liveness remains
  `/health`. Keep failure interval/threshold, exit status, container health and
  traffic-routing behavior separate. Docker health state itself doesn't route
  traffic or prove a restart policy recovered the service.
- Native available/failure/recovery and training target evidence: **NOT RUN** in
  this batch. Don't populate observed fields with expected statuses.

Transition to L44: retain baseline evidence before studying failure scenarios.
The completed private ASGI lifecycle exercise is narrower than real container,
PostgreSQL17 or deployed-provider acceptance; the unresolved L36 write-error
correlation/native L37 regression gates also remain unresolved, not prerequisites
that an offline packaging report can silently waive.
