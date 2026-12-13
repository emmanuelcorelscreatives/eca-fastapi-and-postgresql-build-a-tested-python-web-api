# 36. Guided build: Testing and diagnostics

[Course index](../../../../README.md)

## Learning objective

Build a runnable suite covering valid, invalid, denied and interrupted workflows.

## Materials

For the repaired integrated API, see [write-error correlation and targeted checks](../../../../labs/ticket-api/testing/WRITE-ERROR.md). This is separate from the original standalone logging example.

Read the [Stage 6 source-to-practice reconciliation](../../../../labs/ticket-api/testing/README.md) before using these handouts with the integrated API. It identifies runnable offline checks and native prerequisite gates.

For the integrated successor, see the [runnable lab and stage checks](../../../../labs/ticket-api/LABS.md). The original handouts below remain lesson-specific.

- [Stage 6 workflow suite assembly sheet](resources/01-Stage-6-workflow-suite-assembly-sheet.txt) — Map the demonstration to the existing ticket project without replacing its route, permission, migration, or worker implementations.
- [Test run commands](resources/02-Test-run-commands.txt) — Run a focused check, the workflow file, the complete suite, and an evidence-producing run.

## Check your understanding

The project's principal success and failure paths now have runnable checks.

## Next lesson

Next, seed schema and access-control regressions to see whether the suite catches them.
