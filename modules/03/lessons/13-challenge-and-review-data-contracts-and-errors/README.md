# 13. Challenge and review: Data contracts and errors

[Course index](../../../../README.md)

## Learning objective

Detect and correct an output-field or documentation mismatch in the Stage 2 contracts.

## Materials

- [app.py — compact challenge example](resources/01-app.py-compact-challenge-example.txt) — A self-contained version of the changed detail contract used in the demonstration; keep the deliberate mismatch for the first test run.
- [tests/test_contract.py](resources/02-tests-test_contract.py) — Executable response-body and generated-documentation checks for create, list, and detail operations.
- [Detail-route correction](resources/03-Detail-route-correction.txt) — The single-line application edit to make after retaining the first test run.
- [contract-review.txt](resources/04-contract-review.txt) — Retain the request, expected contract, actual first-run evidence, correction, and rerun result without supplying invented observations.

## Check your understanding

Response schemas exclude internal fields, and the documented contract agrees with its checks.

## Next lesson

Next, map tickets and comments into PostgreSQL-backed models.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [test_contract.py](practice/tests/test_contract.py)
