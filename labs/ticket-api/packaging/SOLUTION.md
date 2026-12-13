# Worked solution: packaging and lifecycle of this ticket API

Use the [saved-command ledger and exact L39 offline setup](SAVED-CLUSTER.md)
for concrete source-to-repository corrections and remaining native gates.

Scope: saved lessons 38–43 (course plan verified 2026-11-03), adapted to the
integrated repository lab. This is package inspection plus a no-listener replay
recipe, not instructions to deploy. Keep the [exercise](EXERCISE.md) and this
solution beside the original lesson handouts.

## 38 · Package contract

Use `labs/ticket-api` as the context and `packaging/Dockerfile` as the Dockerfile.
The builder installs the exact existing `requirements.txt` into `/opt/venv`.
The final same-family Python image copies that environment, only the direct app
Python files, the Alembic config/environment and revision `0001`. Source is
readable but not owned by the `ticket:ticket` runtime user. The exec-form default
is an **import probe**, not a server; it should print `Ticket API package imports OK`
if ever run in a separately approved isolated image test. `.dockerignore` is a
deny-by-default context allowlist, so never place secrets in the admitted paths.
It does not exclude secrets merely by detectable content. No tests, `.local/`,
private key, `.env`, Git data or caches belong in the image. A future revision
needs an explicit context and COPY update. This reuses the full pinned lab lock
(including test libraries), so it is a selective layout, not a proven minimal
image. The base tag is not digest-pinned; size, supply-chain and build compatibility
are unmeasured. No image build or image-command execution was performed.

## 39–40 · Runtime settings and lifecycle gate

- Existing app, seed, worker and Alembic read `DATABASE_URL`; this code does **not**
  load `DATABASE_PASSWORD_FILE`, `APP_ENV`, Compose `.env`, or assemble a URL
  for you. If adapting lesson 39 in a separate sandbox, the launcher reads the
  mounted secret, URL-encodes credentials, sets `DATABASE_URL` only in the intended
  processes, and never prints it. Validate access at the unprivileged runtime UID;
  a host-owner-only bind mount may not be readable by that UID. This solution's
  private Unix-socket replay needs no password file or Compose substitution.
- `LAB_KEY_FILE` is a path to a **local fixture private key**, generated at runtime
  under the learner account and kept out of the image. The actual callable is
  `app.local:app` with factory semantics; `app.main:create_app` requires an engine
  and verifier and `app.main:app` does not exist. Never run the local fixture as a
  public/training-target service. There is no production entry point in this lab.
- Lesson 40 gates the API on migration success in the dependency graph; lesson 42
  gates it by operator sequence (one-shot migration before starting the API).
  A DB health probe is only step one in both. **Reachable DB → matching artifact's
  `upgrade head` exits 0 → `current` confirms `0001 (head)` → local key + seed →
  app factory → readiness and authenticated API smoke.** Nonzero exit, wrong
  database, or stale migration evidence means HOLD. Re-run the matching release's
  migration gate; do not use an older job's zero exit as the current proof.

## 41–43 · Clean-install and no-listener replay card

Prerequisites: Python 3.12, pinned `requirements.txt`, and an already authorized,
private PostgreSQL 16 sandbox with TCP disabled, reachable via an absolute Unix
socket path. Use a **fresh empty database uniquely allocated to this replay** by
that sandbox’s owner; don't run this against a system/production/shared DB, don't
reuse existing rows, don't start/stop host services. If those conditions cannot be
verified, stop at the static exercise. Use a clean private copy of the lab with no
`.venv` or `.local` state. Install from a trusted local wheelhouse on a compatible
platform; if the pinned wheels are missing, record setup NOT RUN, not a version
substitution. The earlier receipt used the same pinned environment, not this
wheelhouse reinstall.

```sh
# Run from the private copy of labs/ticket-api. Fill in the FOUR sandbox values
# only after checking scope. Socket must reside in the private sandbox.
set -eu
umask 077
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --no-index --find-links "$LAB_WHEELHOUSE" -r requirements.txt
python -m pip check
# LAB_DB_USER and LAB_DB_NAME are simple sandbox identifiers; LAB_DB_SOCKET
# is an absolute private Unix-socket directory, not a host or TCP endpoint.
export DATABASE_URL="postgresql+psycopg://${LAB_DB_USER}@/${LAB_DB_NAME}?host=${LAB_DB_SOCKET}"
export LAB_KEY_FILE="$PWD/.local/fixture-key.pem"
python -m alembic upgrade head
python -m alembic current       # Expect 0001 (head); stop if different.
python -m alembic check         # Expect no new upgrade operations.
python -m app.local init-key    # Expect success once; refuses to overwrite.
python -m app.local seed
python -m app.local seed        # Same four subjects; not eight accounts.
python packaging/replay.py     # In-process ASGI; no HTTP listener.
python -m app.worker           # Expect processed=1 in a fresh, idle sandbox.
python -m app.worker           # Expect processed=0 after that one event.
```

Use a second independently allocated empty database, key and working copy to
rehearse the lesson 42 training-profile separation with the **same** pinned
artifact. Do not use the handout's Compose, published ports or remote context.
For cleanup discard only the replay copy’s generated key/environment and have the
sandbox owner remove only the named disposable DB. Never delete a shared volume.

| Check | Expected for this release | Evidence status |
|---|---|---|
| OpenAPI / ticket baseline | `POST /tickets` takes bearer credentials, `Idempotency-Key`, title and description; 201, public ticket shape and returned ID. | Existing contract suite + CLI smoke. |
| Duplicate / changed input | Same account/key/payload → 200 and original ID; changed payload → 409; same key is scoped to the requester. | Existing suite; recipe also checks replay and conflict. |
| Available health | `/health` 200 `{"status":"ok"}`; `/ready` 200 `{"status":"ready"}`. | Existing suite; recipe checks both. |
| Dependency failure | `/health` stays 200; `/ready` 503 `{"detail":"Database unavailable"}` on SQLAlchemy DB error. A ticket failure status is not the readiness contract; observe it separately. | Verified in the private lifecycle run: `/health` stayed 200, `/ready` returned the exact 503 body, and the attempted ticket read returned **500**. The 500 is an observation, not a promised error contract. |
| Recovery | Once the same dependency is reachable, a new `/ready` call can succeed without app restart (`pool_pre_ping` checks stale connections); verify ticket access separately. | Verified: readiness and persisted ticket read both returned 200 after restarting the same private database, in the original app and TestClient context. |
| Controlled shutdown | Exiting `with TestClient(...)` invokes ASGI lifespan shutdown and the sync engine disposal path; a fresh app still retrieves the persisted ticket. | Verified on normal ASGI context exit: a spy wrapping the real synchronous `engine.dispose` counted zero calls before exit and exactly one on exit. No Uvicorn signal, timed drain or `application_stopped` log evidence. |

For lesson 43, a `/health` **availability** probe can remain green during DB
failure. Use `/ready` for traffic eligibility and keep `/health` for liveness.
If this distinction is modeled as a container healthcheck, allow for probe intervals
and failure thresholds; Compose health state alone does not route traffic. Record
before/after configuration and expected outcomes, not fabricated observations.
Container config validation, process-signal shutdown and drain timing remain
unverified. The real outage was verified only with an exclusively allocated local
PostgreSQL child and an in-process ASGI client. Restart explicitly applied the
no-TCP and private socket settings again; startup defaults are not sufficient. The original 18-test and CLI receipts apply to the unchanged API;
the Dockerfile/context received static review only. The new no-listener replay
script also passed a targeted run in the existing private sandbox and pinned venv;
a clean wheelhouse reinstall and second independent-environment replay were NOT RUN.
