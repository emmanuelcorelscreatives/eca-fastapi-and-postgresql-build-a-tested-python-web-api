# Guided route through the eight stages

Always work in the disposable training environment described in README. Keep your
observed output separate from expected output. Solutions below identify code and
executable checks rather than inventing observed success.

| Course lessons | Exercise | Expected / solution check |
|---|---|---|
| 2–7 foundations | Trace request → middleware → dependency → handler → response; open health/docs. | `test_contract_and_openapi`; `app/main.py:create_app` wires the app factory, and `app.state.get_db` exposes the request dependency for isolated overrides. |
| 8–13 contracts | Try whitespace title, title >200 chars, extra requester_id, negative offset and unknown ticket. Compare schema with responses. | 422 for invalid contract, 404 for missing ticket; bounded pagination; test named `test_contract_and_openapi`. |
| 14–19 persistence | Run upgrade, inspect revision and tables; create a ticket and comment, restart API and retrieve them. Explain who commits/rolls back. | `0001` revision, FKs, persisted rows; `get_db` owns one transaction including account lookup. `test_route_failure_rolls_back_whole_unit_of_work` forces an actual database constraint failure after earlier inserts and proves zero partial rows plus a successful same-key retry. |
| 20–25 identity | Request as Alice, Bob, agent and admin. Disable Alice in the disposable DB and repeat. Mint an expired local test token only in tests. | `test_authentication`, `test_disabled_account`, `test_permissions_and_comments`; unauthenticated 401 + Bearer challenge, disabled/unknown account 403, cross-user detail/comments 404, non-admin assignment 403. Do not implement a public token minting endpoint. |
| 26–31 reliability ([offline companion](reliability/README.md)) | Repeat identical key/input, change payload, reuse key as Bob; interrupt before worker commit; run two identical creates concurrently. | `test_idempotency_scope_conflict_and_replay`, `test_concurrent_same_key`, `test_worker_interruption_replay_and_skip_locked`: 201/200, conflict 409, independent Bob scope, rollback leaves no inbox, replay yields one inbox. Worker uses a DB transaction, not FastAPI BackgroundTasks for durable work. |
| 32–37 tests/diagnostics | Read fixture lifetime, temporarily break permission filter or transaction rollback on your own exercise branch, run suite, then restore. Capture a request ID and correlate log JSON. | Suite must catch each regression; `test_logging_excludes_credentials_and_payload` proves correlation without body/token logs. Fixture is a real PostgreSQL integration, not an in-memory replacement. Do not retain broken code. |
| 38–43 packaging/runtime | Review what would be needed before deployment: provider verifier and configuration, non-root image, secrets, migration-before-start, readiness vs liveness and shutdown handling. | [Exercise](packaging/EXERCISE.md) and [worked solution](packaging/SOLUTION.md): package inspection and no-listener replay recipe. No image/Compose/remote validation claimed. Health is process liveness; ready checks SELECT 1. |
| 44–49 recovery | Rehearse before-commit interruption/replay in tests. Separately restore a backup into a NEW disposable database; compare row counts, IDs and revision. | Run the exception/replay test and, separately, `LAB_TEST_RESTORE=1 python -m pytest -q tests/test_restore.py`. Compare revision, counts, ticket ID and event/inbox IDs between source and new database. This is a local logical-restore drill, not real process-kill or platform recovery evidence. |

## Dependency override exercise (lesson 33)

In a test, define a generator yielding a Session connected to your isolated schema,
then set `app.dependency_overrides[app.state.get_db] = replacement`. Request a route,
assert its result, and clear `app.dependency_overrides` in `finally`. Never override
identity in permission tests that are meant to verify signature handling. Never use
an override to claim real provider verification.

## Recovery and handover evidence template

- Python/PostgreSQL/dependency versions and commit:
- Disposable database / schema identity (redact password):
- Alembic revision before/after:
- Baseline request ID / ticket ID / outbox event ID / inbox count:
- Failure injected, actual response and log reference:
- What committed? What rolled back? Evidence query:
- Retry key and observed 200/201/409 result:
- Restore target, backup timestamp, restored counts and retrieval check (or NOT RUN):
- Remaining risks: external provider, revocation, retry scheduling, external delivery,
  packaging, remote deployment, shutdown, backup access and restore procedure:
- Operator next action and cleanup: stop local Uvicorn; keep evidence; drop only your
  own disposable database using your normal PostgreSQL tooling when finished.

Do not downgrade a populated database as a substitute for restore. `alembic downgrade
base` is destructive and only appropriate in an empty disposable migration rehearsal.
