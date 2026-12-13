# 37. Challenge and review: Testing and diagnostics

[Course index](../../../../README.md)

## Learning objective

Demonstrate that seeded schema and access-control regressions reliably fail the relevant tests.

## Materials

Read the [Stage 6 source-to-practice reconciliation](../../../../labs/ticket-api/testing/README.md) before using these handouts with the integrated API. It identifies runnable offline checks and native prerequisite gates.

- [testing-diagnostics-regression-commands](resources/01-testing-diagnostics-regression-commands.txt) — Provides the exact commands for recording, detecting, restoring, and rechecking the two controlled regressions.
- [testing-diagnostics-regression-gate](resources/02-testing-diagnostics-regression-gate.txt) — Defines the evidence required before the tested API is ready to move into packaging.

## Check your understanding

The suite fails for the intended regressions and passes after their correction.

## Next lesson

Next, package the tested API into a minimal application image.
