# L47–49 worked evidence index — incomplete capstone, not deployment acceptance

Scope: repository/source reconciliation. **No new native failure/recovery run.**
For exact revision see the containing repository commit; no outside app delta.
Environment: offline cached Python; only synthetic subprocess-capture assertions
executed in this cluster. No image, Compose service, real account or address.

| Stage / saved condition | Existing actual check or evidence | Status for complete stage |
|---|---|---|
| 1 foundations | `../tests/test_workflow.py::test_contract_and_openapi`; historical tests summarized in VERIFICATION | PENDING full condition review, including waiting/blocking explanation; no new runtime. |
| 2 contracts/errors | Same actual contract test and original schema resources | PENDING full list/detail/error/OpenAPI evidence mapping. |
| 3 persistence/migrations | Historical migration and rollback tests; `../tests/test_restore.py` logical restore | PENDING clean and populated upgrade/candidate compatibility scope not fully covered. |
| 4 permissions | Existing authentication and permissions cases in test_workflow | PENDING review of every acceptance rule; not hosted identity acceptance. |
| 5 durable work | Existing worker interruption/unique inbox and offline companion | PENDING actual separate process/container worker interruption; no external-send guarantee. |
| 6 testing/diagnostics | Exact L35 standalone ASGI example; source map | PENDING integrated correlated write-error and native seeded-regression gates. |
| 7 containers/deployment | Package static review; old private same-app outage/dispose receipt | PENDING image/runtime/UID/Compose/process/deployment verification. |
| 8 capstone | This handover, decision and source reconciliation | PENDING independently observed worker case, candidate compatibility and clean-environment native replay. |

Previous local observations (not replayed): available readiness200/create201;
own private DB stopped → health200, readiness503, ticket read500; restored same
app → readiness200/read original ticket200; normal ASGI exit calls real dispose
once under spy. Scope does not include Docker logs, worker-stop or image restore.
A prior pg_dump/pg_restore checked a synthetic database copy; do not present that
as deployment recovery, backup policy validation, or old-candidate compatibility.

New local artifact-capture checks verify only the saved L47 review script's
subprocess command/result recording, under mocks. They generate synthetic XML
only in private temporary test output. No fake suite XML is part of this pack.

## Fields requiring the actual authorized native run

- Exact immutable image/source, dirty changes, services/settings source: NOT RUN.
- Current revision/migration time/exit, baseline suite and readiness: NOT RUN.
- Primary ticket ID/public fields and worker evidence: NOT RUN.
- Separate DB and worker interruption times/actions/state: NOT RUN.
- Readiness HTTP status/body or connection error, request/log correlation: NOT RUN.
- Ordered recovery actions and original ticket comparison: NOT RUN.
- Baseline vs post-recovery XML/output and actual skipped/failed cases: NOT RUN.
- Non-ready interval: NOT MEASURED; don't compute from incomplete polling.
- Clean-environment replay/independent recipient review: NOT RUN.

## Delivery index and safe handoff

This pack points to [OPERATIONS.md](OPERATIONS.md), [DECISIONS.md](DECISIONS.md),
[README.md](README.md) and this report. Source/migration/dependencies/tests live
one directory above; package exemplar is `../packaging/Dockerfile`. Original
resources retain their own expected paths; choose one canonical delivery location
and link/copy these exact reviewed files before claiming that location exists.
No `delivery/evidence/tests.xml` or `tests-after-recovery.xml` has been produced by
a native capstone run here. Never merge their rows or invent a passing summary.
Next highest-priority action: supply an authorized native stack/identity/worker
and data-preservation owner, then independently verify the gated procedure.
