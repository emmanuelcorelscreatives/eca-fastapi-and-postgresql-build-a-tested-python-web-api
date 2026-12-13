# Saved L44–49: recovery and final-delivery reconciliation

Read the six original handouts and the [actual operating handover](OPERATIONS.md).
This final cluster is **not complete native acceptance**. Its objectives require
containerized failures, application/schema compatibility and a clean-environment
replay. This repository has a local-only API fixture, package exemplar and earlier
private evidence, not an approved training deployment. Original downloads remain
unchanged. The source-faithful gap map below prevents blindly executing their
commands on an incompatible stack.

## Safe setup, inputs and focused exercise

Use the already available Python 3.12/pytest environment pinned in
`../requirements.txt`; no new dependencies, DB URL, account, provider, services or
network. From repository root:

```sh
python -m pytest -q -p no:cacheprovider labs/ticket-api/recovery/test_review_capture.py
```

Inputs are the **actual extracted L47** `practice/review_run.py`, scripted child
exit codes 0, 1 and 5, a fake revision and temporary synthetic outputs. The tests
mock `subprocess.run` before executing that script, so they never execute its full
pytest command, git child, DB or other runtime. This checks artifact capture only.

Exercise: predict the recorded revision/exit code for each child result; then
ask whether a zero exit proves all stage requirements or whether XML exists after
an unsuccessful launcher. Worked results: same child exit is propagated; failed
git yields `unrecorded`; output, command and run metadata are saved. The script
does **not** require XML existence, inspect skips/failures, verify source cleanliness,
record dirty-file contents, or prove any requirement. A synthetic skipped XML in
these tests is intentional evidence of that limit, not a real test-suite result.
The fourth check statically verifies exclusive timestamp-folder creation; collision
behavior isn't executed. Don't run the original root-wide collector to repeat prior
checks or turn this harness's assertions into a capstone acceptance count.

## L44 · Two independent failures, not one

The saved sheet needs exact API/DB/**worker** service names, readiness URL, a real
baseline, and a time window before each interruption. Saved L42 Compose supplies
`api`, `db`, `migrate`, **not worker**. Current `app/worker.py` is a one-shot manual
inbox processor, not a supervised Compose worker. An absent worker cannot be
reported as “stopped”; adding a made-up service name or not calling `deliver_once`
does not establish a live interruption. This native worker case stays OPEN.

Current readiness is `/ready` (not L48's `/health/ready`). Historical private
same-app observations: readiness503, health200, authenticated read500 while its
own PostgreSQL child was down; restore returned readiness/read200. That proves
only the recorded local ASGI scope. It is not new container, log, timed outage,
worker-stop or clean-checkout evidence. A curl connection error is not HTTP503;
without `--fail`, curl can return zero on an HTTP error. Record body/status and
process exit separately. Native case 2 must re-establish its own healthy DB/API/
worker baseline rather than inherit case 1's failure state.

## L45 · Compatibility before application restore

The saved script describes **example** releases 2.4.0/2.3.0 and temporary
`rollback_demo_tickets`: the candidate expects bigint `assigned_agent_id`, while
the newer example has `assignee_id`. No matching native SQL resource is supplied,
only a decision worksheet. The actual repository has integer nullable `agent_id`,
`requester_id` required, and revision `0001`; there are no candidate images or
migrations for those example releases. Do not rename actual columns to imitate
the narration or call revision `0001` proof of compatibility with another image.

Exercise: fill the [decision record](DECISIONS.md) with candidate requirements and
mark each missing input OPEN. Worked decision for this repository: **HOLD image
restoration**, because candidate identity, exact required schema/data semantics,
representative read/write/background rehearsal and write-preservation plan have
not been supplied. The imagined temporary-column check is not an observation.

When separately authorized native recovery exists, distinguish four routes:
compatible candidate + successful restored-copy rehearsal → considered image-only
restore; missing required field/data → reviewed compatibility repair first;
database rollback/backup recovery → separately approved/rehearsed data operation;
unknown compatibility/lost-write handling → HOLD. Database downgrade is not implied
by changing an image, and `downgrade base` is destructive, not routine recovery.

The existing `tests/test_restore.py` is a different logical backup/restore check:
prior evidence used pg_dump/pg_restore to a new database and compared row counts,
revision and ticket/outbox/inbox identity. It is not old-image compatibility,
all-role/extension/sequence recovery certification, or a production restore plan.
No backup/restore is run in this batch. Preserve original backup timing and writes
since that point; recovery must account for them before choosing a real route.

## L46–47 · Handover and eight-stage evidence

Use [OPERATIONS.md](OPERATIONS.md) for actual paths/settings and explicit unknown
contacts rather than fabricated operators. The original narrative says root
OPERATIONS.md, while L48 indexes delivery/OPERATIONS.md: this repository uses the
one file linked here; a future delivery pack must link or copy it explicitly.
There is no root Compose stack to launch with the saved commands.

Use [REPORT.md](REPORT.md) to separate each requirement from a named check and
retained observation. Every stage remains PENDING until **all** its conditions
are met; partial historical tests are not an eight-row PASS. L36 correlated
integrated error logs and L37 native mutation gates remain open. The old L47
collector runs the entire suite from its current working directory. From repo
root it may collect unrelated companions and skip native DB checks; from lab root
it uses that lab's pytest config. Record actual CWD and selected scope. Do not
infer green native evidence from exit0 or the presence of a tests.xml file.

## L48 · Assemble, don't fabricate a delivery pack

Saved commands assume api/db/worker/migrate, localhost:8000 and `/health/ready`.
Actual accepted package has no Compose worker or production entrypoint and uses
`/ready`. Migration success must precede API startup, for the exact release/DB;
L42's operator sequence is not a dependency edge proving that. Keep the original
readiness body and ticket ID across an independently authorized failure/recovery.

Inputs required before native execution: approved disposable stack and service
names, immutable image/source identity, matching dependencies and migration,
proper verifier/settings delivery, safe test identity/input/cleanup, a worker
operating route, authorized failure boundary, evidence location and secret review.
No native sequence is runnable until those gates are met. Don't insert the local
key-issuing fixture into a deployed image as a shortcut.

L48 commands write XML under `delivery/evidence` without first creating that
folder. On an authorized future run create the output directory before capture,
check the command's exit **and** collected/skipped cases, preserve baseline and
post-recovery reports separately, and stop on setup/migration failures. This is a
command correction, not a claim those files exist in this repository. No fake
`tests.xml` or `tests-after-recovery.xml` is distributed with this guide.

## L49 · Clean replay is still a gate

Saved `git clone`/Compose/SSH/network commands are not run here. A clean checkout
is insufficient if persistent project volumes or settings from an earlier run
remain. Record exact commit, fresh isolated storage, environment, actual image,
controlled migration, API contract and baseline, authorized outage and recovery,
and same-ticket field comparisons. A fixed `capstone-replay-49` project name can
collide with older state; allocate an approved unique name and verify empty
storage rather than deleting an unknown volume. Never remove data to simulate
an outage. Current partial API/ASGI/private restore history does not satisfy this
clean-environment container reproduction requirement.

Completion presentation: list open gates with owners to be assigned. End with
accurate limits and the highest-priority next native verification, not a claim
that a static handover has delivered the integrated containerized capstone.
