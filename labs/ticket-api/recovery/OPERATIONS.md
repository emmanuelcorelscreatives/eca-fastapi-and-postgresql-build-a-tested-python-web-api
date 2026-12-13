# Ticket API operating handover — repository-local, native operation HOLD

## Start here

Environment: **local training fixture and offline teaching materials only**.
Working directory for app paths: `labs/ticket-api` from repository root.
Primary/alternate operational contact: **UNASSIGNED**; parent/course reviewer must
supply an approved contact before any deployed operating handoff. Do not use this
file as authority to start a service. No Compose service names, remote log host,
training verifier or deployed address have been verified for this repository.

First safe check: read `app/main.py`, `alembic.ini`, `packaging/SAVED-CLUSTER.md`
and the scoped evidence in `VERIFICATION.md`. `packaging/Dockerfile` defaults to
an import probe, not an API; its static review is not a successful image build.

## Setting/access register — names, never values

| Setting | Consumer/purpose | Source/access owner/delivery |
|---|---|---|
| DATABASE_URL | app, Alembic, local seed and manual worker; PostgreSQL+psycopg URL | Approved private training source; owner and delivery unresolved. Do not print full URL. No DB use authorized for offline checks. |
| LAB_KEY_FILE | `app.local` fixture PEM path; local issuer/verifier | Generated privately in separately authorized local lab; never ship key/image or promote fixture auth to real deployment. |
| LAB_TEST_DATABASE_URL | existing native tests only, schema-isolated DB | Requires disposable authorized PostgreSQL. Native tests not rerun here. |
| LAB_TEST_RESTORE | optional native restore opt-in | Requires owned disposable server, CREATEDB and matching client tools. Not enabled/executed here. |
| APP_ENV / DATABASE_HOST/USER/NAME/PASSWORD_FILE | saved standalone L39 config probe only | Synthetic inputs, not settings loaded by the integrated app. |

No `.env` loader is implemented. Git/context ignore rules do not remove already
tracked secrets or establish container secret-file access. No real provider
credential/source is configured; resolve that separately rather than inventing it.

## Runtime/migration route — not executed by this handover

Existing API factory: `create_app(engine, verifier)`; `app.main:app` absent.
Local fixture factory: `app.local:app` with factory semantics, private only.
Migration files: `alembic/env.py`, `versions/0001_initial.py` with revision `0001`.
Conditional approved migration commands from lab root: `python -m alembic current`,
`python -m alembic history --verbose`, then only after review/authorization
`python -m alembic upgrade head`. Never upgrade/downgrade as an automatic retry.

Normal native startup order must establish intended DB/release, migration exit
and current revision, actual configured runtime factory, then readiness and an
approved functional check. There is no safe copy-paste Compose up procedure for
a stack not yet supplied. Routine checks should not create ticket data without
an agreed synthetic identity, input and cleanup procedure.

Current liveness `/health`: expected 200 `{"status":"ok"}`.
Readiness `/ready`: expected 200 `{"status":"ready"}`, SQLAlchemy failure → 503
`{"detail":"Database unavailable"}`. These aren't the saved async /health/ready
example body. API success alone does not prove worker delivery.

Worker: `python -m app.worker` is a **single** manual in-app inbox attempt, prints
processed=0 or 1. No loop/supervised Compose worker, external mail provider or
production restart policy is implemented. Determine pending outbox and associated
inbox rows with approved read-only tools before any replay; no delivery inference
from absence of logs. Reconcile provider ambiguity rather than blindly resending.

## Logs and evidence access

API logger name `ticket_api`; middleware emits completion JSON to configured
Python logging handlers. No fixed file destination, retention or deployed log
access route has been established. There is no `application_stopped` event in the
current app. It generates request IDs; do not assume incoming IDs are honored or
unhandled write errors produce correlated ERROR records. Preserve synthetic-safe
time/environment/request ID and compare observed status versus error response.
Container log commands in originals apply only after actual services are known.

Historical evidence exists in the owner's private receipts; student-accessible
scope summaries are in `../VERIFICATION.md` from this directory. Do not distribute
private DB logs, keys or URLs with the handover. Unknown log/backup/access owners
remain an operating gap, not an invitation to guess a shared account or hostname.

## Recovery, upkeep and unresolved owners

Read [DECISIONS.md](DECISIONS.md) before considering image/database changes and
[REPORT.md](REPORT.md) before asserting acceptance. Required roles to assign:
release/schema authorizer, backup/restore operator, worker tools owner, incident
escalation contact and secret-access owner. Cadence/retention/RPO/RTO not measured
or agreed. Record these as OPEN; no automatic failover, uptime or recovery promise.
No container/process/customer-data operation is authorized by this document.
