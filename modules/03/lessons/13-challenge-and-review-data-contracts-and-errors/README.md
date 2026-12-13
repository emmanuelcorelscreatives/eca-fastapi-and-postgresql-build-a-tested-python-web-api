# 13. Challenge and review: Data contracts and errors

[Course index](../../../../README.md)

## Learning objective

Detect and correct an output-field or documentation mismatch in the Stage 2 contracts.

## Materials

- [app.py — compact challenge example](resources/01-app.py-compact-challenge-example.txt) — A self-contained version of the changed detail contract used in the demonstration; keep the deliberate mismatch for the first test run.
- [tests/test_contract.py](resources/02-tests-test_contract.py) — Executable response-body and generated-documentation checks for create, list, and detail operations.
- [Detail-route correction](resources/03-Detail-route-correction.txt) — The single-line application edit to make after retaining the first test run.
- [contract-review.txt](resources/04-contract-review.txt) — Retain the request, expected contract, actual first-run evidence, correction, and rerun result without supplying invented observations.

## Run the challenge from a scratch copy

Copy the entire `practice/` folder to a writable scratch location. In that copy,
`app.py` must sit beside `tests/`, and the current directory must be the one
containing `app.py`. Use the course Python environment with FastAPI, HTTPX and
pytest available. Do not run against the integrated ticket API. The challenge
uses TestClient in-process; no server or database needs to be started.

1. Run `python -m pytest -q tests/test_contract.py` **before** editing `app.py`.
   Expect the two detail checks to fail: the response contains `internal_note`,
   and the documented detail schema points to `TicketInternal`. The create and
   list checks should pass. Record the actual results in the review worksheet.
2. Apply only the [detail-route correction](resources/03-Detail-route-correction.txt)
   to your scratch `app.py`, replacing the detail route’s `response_model` with
   `TicketPublic`. Leave the fixture and tests unchanged.
3. Run the same command again. Expect all six cases to pass. If collection fails
   with an import error, check the working directory and `app.py` before treating
   the output as the intended contract failure.

## Check your understanding

Response schemas exclude internal fields, and the documented contract agrees with its checks.

## Next lesson

Next, map tickets and comments into PostgreSQL-backed models.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [app.py](practice/app.py) — unchanged challenge starter, including the deliberate mismatch.
- [test_contract.py](practice/tests/test_contract.py)
