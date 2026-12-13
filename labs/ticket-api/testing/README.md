# Stage 6: source-to-practice reconciliation, lessons 32–37

Read this before copying the original lesson downloads into the integrated API.
They teach valid testing boundaries, but several concrete project names and fixture
strategies differ. The original downloads and scripts are preserved; this companion
is an accurate adaptation, **not acceptance of an invented replacement API**.
Adjacent lesson 31 covers worker interruption; lesson 38 packages the tested artifact.
Do not claim packaging readiness until the native gates below are actually met.

## Setup and inputs: bounded offline route

Use Python 3.12 and the already prepared environment pinned by
`../requirements.txt` (FastAPI, HTTPX/TestClient and pytest). No installs, DB URL,
credentials, provider, Uvicorn or HTTP listener are needed. From repository root:

```sh
# Use the Python executable in your existing pinned lab environment.
python -m pytest -q -p no:cacheprovider labs/ticket-api/testing
```

Only this new directory is selected. Do not run the earlier full suite to establish
these new outcomes. If the pinned environment is unavailable, stop with SETUP NOT
RUN rather than silently installing or treating skipped DB cases as passes.
`logging_demo.py` is the **exact code block** extracted from lesson 35's handout,
without its text wrapper. It is standalone, deliberately not merged into the
integrated API. Tests restore logger handlers/level/propagation/disabled state after
loading it, because its import configures the shared `ticket_api` logger.

Inputs: valid ticket ID 42; `simulate_failure=true` to raise the handout's OSError;
fake `Authorization: Bearer TRAINING_SECRET_42` only; second ID 43; unmatched URL.
TestClient runs requests in-process. Its logging output is captured in memory.
No SQLite surrogate or live PostgreSQL is used by these checks.

## 32 · Isolated fixtures: reconcile before adapting

**Exercise:** Trace setup/teardown dependencies in the saved fixture, then identify
which connection a request actually uses. Explain why a session commit may be
undone by an outer transaction, and what lies outside that boundary.

**Worked answer:** The handout builds `test_engine` once, then a per-test
connection/outer transaction, sessions joined with `create_savepoint`, a fresh app,
a DB dependency override and a lifespan-managed client. Teardown reverses this
order. The two parametrized probes each expect zero rows before insert and one
after session commit. A second test beginning at zero is the essential assertion.
The suffix `_test` is only a guard: the recipe **drops tables**, so don't run it
against a database you need. Model `create_all` is not migration verification.

For this repository: `Base` is in `app/db.py`, `create_app(engine, verifier)` requires
two explicit arguments, and the exact DB dependency is `application.state.get_db`.
The existing `tests/conftest.py` instead reads `LAB_TEST_DATABASE_URL`, allocates a
new random schema for each test, migrates through a supplied connection, and drops
only that schema. It does **not** implement the lesson's savepoint strategy. Retain
this successful accepted fixture rather than pasting destructive table drops over
it. The static map check only verifies this source distinction. Native savepoint
probe behavior remains **NOT RUN** in this batch; no PG service is authorized.

## 33 · Override the real seam, not a missing publisher

**Exercise:** Locate the handout's publisher dependency in the current app. Decide
whether adding a fake under that name would redirect any actual route.

**Worked answer:** It is absent. The handout assumes an async
`get_notification_publisher` injected into the route. The current API atomically
writes an `OutboxEvent`; its separate worker creates an in-app inbox entry. A new
unused override entry cannot test publication and should not be called acceptance.
Do not add a second publisher/route to manufacture the demonstrated architecture.

For an existing DB override use **the exact callable object**
`application.state.get_db`, not a call result. Save any previous mapping, install
the replacement on the same application used by TestClient, then restore only that
key in `finally`. Example adaptation (context only, needs an already authorized
isolated migrated PostgreSQL test engine; NOT RUN here):

```python
from sqlalchemy.orm import Session

key = application.state.get_db
missing = object()
previous = application.dependency_overrides.get(key, missing)
def replacement():
    with Session(test_engine, expire_on_commit=False) as db, db.begin():
        yield db
application.dependency_overrides[key] = replacement
try:
    # Send requests with existing env() signed synthetic identity headers.
    # Keep actual account/ownership checks active.
    ...
finally:
    if previous is missing:
        application.dependency_overrides.pop(key, None)
    else:
        application.dependency_overrides[key] = previous
```

This replaces DB session acquisition, **not external notification delivery**. The
saved recording-publisher recipe remains conditional on an app actually exposing
that seam. No current app publisher equivalence or queue acceptance is claimed.

## 34 · Migrations, ownership and rollback

**Exercise:** For each handout assertion, identify the actual schema/route and the
error that would invalidate a test even if its HTTP assertion looked correct.

**Worked mapping:**

| Saved example | Current repository | Required check / unresolved evidence |
|---|---|---|
| `app.main.app`, `UserContext`, `get_current_user` | Factory with engine/verifier; DB `Account` identified by verified subject | Use the existing env factory and signed local Alice/Bob credentials. Do not override permissions. |
| `owner_id` | `Ticket.requester_id` | Alice creates, Bob reads same ID → 404, Alice reads → 200; inspect requester ID with a separately opened session after the request. |
| Title-only POST | Title + description + `Idempotency-Key` + bearer header | Missing description/key gives unrelated 422; don't mistake it for the intended validation check. |
| `TicketEvent`, `/resolve`, `append_resolution_event` | No such model/route/service | Existing actual unit is reservation → ticket → outbox, and inbox effect → delivery timestamp. Do not pretend `/status` writes a nonexistent event. |
| Alembic schema | `alembic/versions/0001_initial.py`, revision `0001` | Inspect real migrated `tickets.requester_id` nullability and `outbox_events.ticket_id` FK, compare current heads. Parsing migration text alone cannot pass this gate. |

Prior accepted PostgreSQL tests include `test_permissions_and_comments`,
`test_route_failure_rolls_back_whole_unit_of_work`, and
`test_commit_failure_cannot_send_success` in `../tests/test_workflow.py`. They are
historical evidence for those actual paths, not new lesson-34 native execution.
Keep the handout's distinction: if checking actual commit/rollback, don't wrap the
API in a test-wide transaction which hides commit behavior. The lesson-32 savepoint
recipe and lesson-34 commit integration tests have different jobs.

## 35 · Exact standalone logging example

**Exercise:** Predict the valid lookup, simulated failure, and sentinel test before
running `test_lesson35.py`. Correlate records by ID rather than position alone.

**Worked results from the exact handout source:**
- `/tickets/42`: 200 `{"id":42,"status":"open"}`; one INFO `request_complete`
  with route template `/tickets/{ticket_id}`, method, status and the response ID.
- `/tickets/42?simulate_failure=true`: 503 `{"detail":"Ticket storage unavailable"}`;
  ERROR `ticket_lookup_failed` has component `ticket_store` and error kind `OSError`;
  INFO completion shares its generated ID and response `X-Request-ID`.
- Fake `TRAINING_SECRET_42` is absent from those records/error response. Unmatched
  URL logs `unmatched`, not query text. A subsequent request gets a different ID;
  outside-request logging sees `-`. The middleware resets context in `finally`.
- A direct middleware call whose `call_next` raises an unhandled RuntimeError resets
  context but emits **no correlated completion/error record**. Do not infer blanket
  error coverage from the caught OSError example.

These are standalone ASGI observations, not integrated API storage failures,
provider logs, access-log configuration or all-secret redaction certification.

## 36 · Assemble the workflow suite without hiding the gaps

**Exercise:** Fill expected/observed/evidence for valid, invalid, denied and
interrupted paths. Name exactly which layer has been replaced in each test.

**Worked plan for the actual API (native execution remains gated):**
1. Valid: full title/description, requester headers and new key → 201, then 200 GET;
   query the matching ticket/requester and outbox via another committed session.
2. Invalid: send a blank title **with valid description/key/identity**, require 422
   with `title` in error location. Use a unique synthetic description as a lookup
   marker; require no matching ticket and unchanged reservation/outbox counts.
3. Denied: Alice creates, Bob receives exactly 404 with no private title; Alice still
   reads the same ID. A nonexistent ticket is not a substitute for denied ownership.
4. Interrupted: actual event/constraint failure on the test engine, remove it in
   `finally`; require generic 500 and no inserted ticket/reservation/outbox. This
   must supplement, not replace, a failure after prior statements have flushed.
5. Correlation: the integrated unit-of-work failure path is now covered by a
   **targeted offline ASGI/SQLite check**, not native PG acceptance. Read
   [WRITE-ERROR.md](WRITE-ERROR.md) for the exact sanitized response/log contract,
   setup, injected failure points, rollback scope and residual native gate.
   Incoming request IDs still are not trusted/consumed. The exact standalone
   L35 example remains unchanged and is not this integrated implementation.

Keep success, native database and offline source checks in separate reports. No
`tests/test_workflows.py` exists in this repo; the old run sheet's node names are
not copy-ready commands. This companion's focused command is the one above.

## 37 · Native regression gate: unresolved, not replaced by AST tests

The saved commands reference nonexistent `0001_create_ticket_tables.py`,
`app/security/permissions.py`, and integration test node IDs. Actual migration is
`0001_initial.py`; the ownership decision is nested `visible` in `create_app`.
A fresh allowed PG fixture is required to inspect the real migrated column. With
such authorization, write the native test first: inspect column records into a
name-keyed dictionary, require requester nullability false. Baseline must pass;
only in an isolated copy change that migration column to nullable, keep the test
unchanged, require assertion failure/pytest 1, retain patch/XML/stdout, restore and
require the identical test passes. An AST check of the declaration is **not** this
experiment. No schema mutation or app permission weakening was executed here.

For access-control detection, baseline the actual Alice/Bob same-ticket test before
considering an explicitly authorized isolated regression exercise. Require expected
404, and distinguish import/setup errors from behavioral failure. Do not weaken or
edit deployed/source permissions in order to claim coverage. Preserve both negative
and restored evidence separately and follow the handout's final recovery gate.
Until those native mutation gates and native database revalidation of the
changed integrated error path have been met, do not say the complete lesson-37 review has passed or the course is ready
for containers. The earlier successful lifecycle and offline Stage-5 checks are
preserved but not replayed as substitute evidence for this cluster.
