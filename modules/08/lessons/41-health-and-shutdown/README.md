# 41. Health and shutdown

[Course index](../../../../README.md)

## Learning objective

Verify readiness behavior during dependency failure and graceful application termination.

## Materials

Use the [local packaging and lifecycle exercise](../../../../labs/ticket-api/packaging/EXERCISE.md) and [worked solution](../../../../labs/ticket-api/packaging/SOLUTION.md) with the integrated ticket API.

- [health-and-shutdown-code.txt](resources/01-health-and-shutdown-code.txt) — Provides the exact lifespan, liveness, and readiness code to merge into the existing FastAPI application.
- [health-and-shutdown-commands.txt](resources/02-health-and-shutdown-commands.txt) — Provides a repeatable command sequence for the available, unavailable, recovered, and controlled-shutdown checks.
- [health-and-shutdown-verification.txt](resources/03-health-and-shutdown-verification.txt) — Records the observable evidence that readiness changes with the database state and shutdown runs the application cleanup path.

## Check your understanding

The service communicates when it can serve requests and how it stops.

## Next lesson

Next, run the API and database in containers and deploy to the training target.
