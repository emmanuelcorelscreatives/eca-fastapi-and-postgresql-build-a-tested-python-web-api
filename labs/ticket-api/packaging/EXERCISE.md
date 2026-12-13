# Stage 7 exercise: package, gate, and verify the ticket API

Use the [saved-command ledger and exact L39 offline setup](SAVED-CLUSTER.md)
for concrete source-to-repository corrections and remaining native gates.

**Lessons 38–43. Local training only.** No image build, Compose up, network
listener, or deployment is needed to complete the static exercise. The original
handouts are pinned course references. Use the actual integrated lab, not a pasted
second FastAPI application. Write a short answer to each task before opening the
[worked solution](SOLUTION.md).

| Lesson | Task | Acceptance check |
|---|---|---|
| 38 · Container packaging | Draw build vs runtime layers using `Dockerfile` and `../.dockerignore`. Identify the final user, entry command, what files can enter the context, and one size/reproducibility limitation. | Non-root runtime; code/migration present; signing key, env files, caches and tests absent; default command doesn't start a service. |
| 39 · Runtime configuration | Identify how both Alembic and the API get the same DB target. Describe translating a private password file into the current runtime contract, and where the local signing key lives. | No secrets in image, env examples, command history, or evidence; distinguish supplied `*_FILE` examples from the variables actually implemented. |
| 40 · Migration and startup order | Order DB reachability, migration exit, revision check, fixture setup, API startup and a probe. Decide what happens if the migration exits nonzero or was only for an old release. | API held on migration failure; matching artifact/revision required; `SELECT 1` alone cannot attest to schema readiness. |
| 41 · Health and shutdown | Match the older `/health/live` and `/health/ready` to this app’s routes. Predict available, unavailable and recovered statuses. Explain what ASGI context exit checks versus actual process shutdown. | Correct paths/body shapes; liveness and readiness remain distinct; don't claim signals were exercised. |
| 42 · Guided build | Write a clean-install/replay card for the same release in two separate **disposable** practice environments, without a training target. Which artifacts are reused and which state must be separate? | Same files and dependency pins; separate DB and key; no shared volume, port, external target, or saved credentials. |
| 43 · Challenge and review | Choose a documented operation from OpenAPI. Predict first request, same-key replay, changed-input conflict, and the independent readiness failure. Explain the probe correction. | Compare expected and observed values separately; `GET /health` masking a failed DB is a probe-selection defect, not proof the process died. |

Evidence row: `artifact/commit | event or request | expected status / shape |
observed result or NOT RUN | redacted request ID / receipt | next decision`.
Keep credentials, URLs containing credentials, tokens and raw logs out of evidence.
For this exercise, compare your prediction with the isolated observations in the
worked solution; do not stop any database service.
