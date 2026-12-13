# Stage 5: Background work and reliability, offline companion

Use this path through saved lessons **26–31** when no database service, HTTP
listener, or provider is available. The original downloads are unchanged. In
particular, lesson 28's `SessionLocal`, `app.worker.tasks` and `outbox_messages`
examples do not match this repository. Do not paste those commands into the lab.
This companion connects the saved exercise objectives using harmless synthetic
fixtures; it does not replace the integrated PostgreSQL API.

From the repository root, using the lab's existing pinned Python environment
(Python 3.12, FastAPI/TestClient, HTTPX and pytest from `../requirements.txt`):

```sh
python -m pytest -q labs/ticket-api/reliability/test_fixtures.py
python labs/ticket-api/reliability/fixtures.py
```

If the environment is absent, use the pinned requirements and an available
trusted offline wheelhouse, or mark the run not performed. No DB/service config,
credentials, files containing customer data, or network calls are needed. The
27/29 checks load the actual adjacent saved `practice/*.py` code via paths relative
to the repo, so keep those files with the companion. In-memory SQLite is part of
the Python runtime and opens no file database. ASGI TestClient and HTTPX
MockTransport open no application listener and never contact a provider.

## Exercises and worked checks

| Lesson | Try before reading the assertions | Worked result and evidence |
|---|---|---|
| 26 · Acceptable loss | Classify an optional display hint, required notification, permission check, and long computation. Observe a hint before and after warm; create a fresh app. | Only the small recomputable hint is suitable. Required notifications need a recoverable handoff, permissions precede success, and long work isn't lightweight. GET starts with `null`, warm returns `hint_requested: true`, GET then shows `Ticket 42 quick hint`; fresh app returns `null`. TestClient waits for the background callable; this is not a measure of response timing or a process crash. |
| 27 · Durable boundary | Feed the saved `run_once` scaffold a lease fixture. Try to claim again before the deadline, advance the fake clock, then try to acknowledge using the old token. | No claim while leased; at the expiry tick old ack is false; replacement gets a different claim token; only replacement finishes and the stub records ticket 101 once. This fixture's boundary is exclusive at expiry; the handout's SQL uses a strict `<` reclaim comparison, so use a time after the deadline when reasoning about that SQL. No real lease expiry, locking, or external send measured. |
| 28 · Idempotency | Reuse Alice's key with normalized equivalent input, then with changed input; submit Bob's operation and a genuinely new Alice key. | Model returns `(201, 1)`, `(200, 1)`, `(409, None)`, `(201, 2)`, `(201, 3)`. Totals: three tickets, three reservations and three outbox rows. `reservation` is the fixture's equivalent of the integrated `idempotency_records`, not a `tickets.idempotency_key` column. These tuples model HTTP results, not logged API responses. |
| 29 · Retry budget | Predict attempts for 503 → synthetic read timeout → 503, 429 → 202, 401, and a whole-attempt deadline. Identify what is retained and what is not logged. | Original `deliver_notification` runs on scripted MockTransport. Outcomes: exhausted after 3, success after 2, stop after 1, exhausted after 3 deadlines. Verify same `Idempotency-Key`, capped pauses, failure status/type and synthetic request ID. Tests replace backoff sleep with a recorder and shorten the attempt deadline; this does not measure real transport timeouts. Fixture 202 means accepted by the stub, not externally delivered. |
| 30 · Transaction boundaries | Interrupt creation after the reservation and ticket but before outbox insert; repeat safely. Interrupt the inbox transaction before commit. | First rollback leaves 0 reservations/tickets/outbox rows; retry creates one of each. Worker interruption leaves pending outbox and 0 inbox rows; retry commits one inbox effect and acknowledgement together. Synthetic redelivery does not add another inbox row. |
| 31 · Failure and replay review | Run the trace; locate the first duplicate effect and explain what prevents the next one. | `pending/0 → pending/1 → pending/2 → pending/1 → pending/1 → delivered/1 → delivered/1`. The separate intentionally unprotected review fixture shows a duplicate synthetic row, then demonstrates a unique effect key. This is not the atomic inbox transaction in lesson 30. |

Record expected versus observed status, stable ID, effect count and the boundary
that committed or rolled back. A stable ID and one database row are **not** proof
of one external send: a remote provider can accept work before a reply is lost.
The retry helper is educational; its broad transport retry policy is not a
provider contract. Reconcile ambiguous sends before retrying a real provider.

## Integrated API crosswalk

The accepted API uses `tickets`, `idempotency_records`, `outbox_events` and
`inbox_notifications`; review `../app/main.py` and `../app/worker.py`. Request
reservation, ticket and outbox commit together; PostgreSQL claims use row locks
and `SKIP LOCKED`; the in-app inbox effect and delivery timestamp commit together.
The lesson 27 lease scaffold describes a separate adapter pattern, not this
worker's locking mechanism. The offline models do not validate PostgreSQL
concurrency, real process crashes, external-provider behavior or deployment.
