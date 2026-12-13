# 35. Structured logging

[Course index](../../../../README.md)

## Learning objective

Record a correlated request and operational error without logging secrets.

## Materials

For the repaired integrated API, see [write-error correlation and targeted checks](../../../../labs/ticket-api/testing/WRITE-ERROR.md). This is separate from the original standalone logging example.

Read the [Stage 6 source-to-practice reconciliation](../../../../labs/ticket-api/testing/README.md) before using these handouts with the integrated API. It identifies runnable offline checks and native prerequisite gates.

- [Structured logging runnable example](resources/01-Structured-logging-runnable-example.txt) — Provide the complete standalone FastAPI example and the commands used to inspect request correlation and a fake-secret sentinel.

## Check your understanding

Operational events can be connected without exposing credentials.

## Next lesson

Next, assemble the valid, invalid, denied and interrupted test suite.
