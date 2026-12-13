# 42. Guided build: Containers and deployment

[Course index](../../../../README.md)

## Learning objective

Run the API and PostgreSQL locally in containers and deploy the service to a training target.

## Materials

Use the [local packaging and lifecycle exercise](../../../../labs/ticket-api/packaging/EXERCISE.md) and [worked solution](../../../../labs/ticket-api/packaging/SOLUTION.md) with the integrated ticket API.

For the integrated successor, see the [runnable lab and stage checks](../../../../labs/ticket-api/LABS.md). The original handouts below remain lesson-specific.

- [compose.yaml](resources/01-compose.yaml) — Compose definition for the existing ticket application image, PostgreSQL, and a separate migration job.
- [Container run sequence](resources/02-Container-run-sequence.txt) — Repeatable local run, isolated training-target simulation, and conditional remote-target commands.

## Check your understanding

Explain how a migration job, readiness and liveness differ. The runnable repository lab is local-only; the supplied deployment handouts are references, not verified container or training-target evidence.

## Next lesson

Next, compare the running API with its documentation and force a dependency failure.
