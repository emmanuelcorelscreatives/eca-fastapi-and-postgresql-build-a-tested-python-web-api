# L35/L36 actual learner API: data-minimized database-error correlation

The saved L36 objective requires an interrupted write and correlated operational
error without logging its input. Previously `diagnostics` awaited `call_next`
before adding a response ID or logging; a DB unit-of-work failure bypassed both.
This repair modifies the **actual** `app/main.py` route dependency and middleware,
not the standalone L35 example or a replacement API.

## Contract and boundary

The request-scoped `get_db` still uses the same session and `db.begin()` context.
A `SQLAlchemyError` during that unit of work is caught **after** the session and
transaction contexts unwind, then converted into an internal, payload-free signal.
Middleware handles only that signal, returning 500
`{"detail":"Internal Server Error"}`. No HTTP error, arbitrary application
exception, validation error or readiness contract is broadly swallowed. The signal
is not a new public response type. Read failures inside this same unit of work
also receive the generic treatment; it does not classify the SQL statement as a
write or retain the error value to inspect it.

A fresh server-generated UUID is returned as `X-Request-ID`. The ERROR JSON and
structured LogRecord extras contain **only** fixed event
`database_unit_of_work_failed`, that ID and status500. Normal completion JSON then
records the same ID, status500, method and duration. No exception string, traceback,
SQL/parameters, route/path/query, request body, header, idempotency key or incoming
request ID is copied into the error event. No `exc_info` or `stack_info` is used.
Ordinary completion behavior remains unchanged. Incoming IDs are not trusted.

## Setup, exact inputs and exercise

Use the existing pinned Python 3.12 environment, from repo root, without installing
anything. Select **only** this new file; the old full18tests, standalone logging
and other successful cases are not reexecuted:

```sh
PYTHONPATH="$PWD/labs/ticket-api" python -m pytest -q -p no:cacheprovider \
  labs/ticket-api/testing/test_write_correlation.py
```

Fixtures create a disposable SQLite `:memory:` engine (StaticPool, sequential
TestClient requests), real existing models, Alice/Bob requester rows and a ticket.
A local verifier maps two synthetic strings to those subjects; no real credentials
or token/provider verification. The request is the actual POST
`/tickets/{id}/comments` with an existing ticket, valid `body`, fake bearer header,
query sentinel and incoming-ID sentinel. This route's real session dependency and
comment write execute; no database override replaces the unit of work. SQLite
metadata creation is **not Alembic migration or PG contract verification**.

Exercise: predict whether an exception after flush and an exception on context
commit could emit 201, whether the pending comment survives, and whether incoming
IDs or any sentinel should appear in shared output. Then inspect the two injected
cases and four HTTP controls. The SQLAlchemy Session event listener is removed in
`finally`; pytest closes each private engine fixture, with no global listener left.

## Worked observed outcomes — six newly affected cases

- Inject generic `SQLAlchemyError` from `after_flush`: pending comment is visible
  within its transaction before interruption; response500, zero persisted comments.
- Inject at `before_commit` after the route's flush: same result, no false 201.
  This is a precommit injection, **not** a database rejecting COMMIT or a deferred
  PG constraint proof.
- ERROR event, completion JSON and response share the same generated ID; no driver,
  body, query, bearer or client-ID sentinel appears in response/headers/log text.
  LogRecord has no traceback/stack capture. With injection removed, retry returns
  201 and one comment; retry has a fresh ID.
- Missing bearer remains401 with `WWW-Authenticate: Bearer`; wrong requester404;
  invalid missing body422 at the expected field; valid comment201. These emit
  ordinary INFO completion records, not DB ERROR events.

These results establish ASGI handling and **SQLite** rollback under this fixture.
They do not revalidate native PostgreSQL transactions, concurrent requests,
reservation/ticket/outbox atomicity, actual driver failures, network, external
identity/notification delivery, Uvicorn/container behavior or production logging
configuration. Revalidate the changed dependency/error path in a separately
permitted native environment before claiming those old native results apply to
this app revision. Preserve prior receipts as historical, not new acceptance.
