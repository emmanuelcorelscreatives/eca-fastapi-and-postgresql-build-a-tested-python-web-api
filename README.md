# FastAPI and PostgreSQL: Build a Tested Python Web API

Emmanuel Corels Academy

Build one coherent support-ticket API across eight practical stages. You will move from a working FastAPI skeleton to documented endpoints, PostgreSQL data, requester and staff permissions, a notification workflow, regression tests and a containerized deployment. Guided builds show how the pieces fit together; stage challenges give you opportunities to diagnose failures and retain evidence of what you fixed. You will finish with a reproducible service and a failure-and-recovery report. Designed for intermediate Python developers who know modules, exceptions, tests, HTTP and basic SQL. The course uses a tested, recorded tool combination; hosted or paid capabilities are not assumed, and any supplied simulation is identified as such.

## Using these materials

### Get the complete project and prepare Ubuntu

Obtain the complete course repository, not an individual Python download. On its
repository page, use **Code → Download ZIP**, extract the ZIP with Ubuntu's Archive
Manager, and open a terminal in the extracted folder containing this README,
`modules/` and `labs/`. Keep that directory structure intact. Alternatively, with
Git already available, copy the repository page's HTTPS clone address (without
credentials), run `git clone <copied-HTTPS-address>` with that placeholder replaced,
and `cd` into the new repository folder. Do not type the angle brackets literally.
Use the release/commit specified by your course materials; ZIP downloads do not
include Git history, and neither acquisition route installs Python dependencies.

Ubuntu 24.04's Python 3.12 needs the matching virtual-environment package **before**
the first `python3 -m venv` or `python3.12 -m venv` command. Check the interpreter
with `python3 --version`. If virtual-environment creation reports missing
`ensurepip`, have your machine's authorized administrator install `python3-venv`
for Ubuntu's default Python 3.12, or `python3.12-venv` for that explicitly selected
interpreter, using the approved Ubuntu package source. On your own authorized
Ubuntu machine the usual package commands are `sudo apt update` followed by
`sudo apt install python3-venv` (or `sudo apt install python3.12-venv`). Do not
change a shared lab machine without permission or use `sudo pip` as a workaround.
Then create a fresh virtual environment and continue with the selected lesson's
setup. A failed creation may leave a partial `.venv`; do not activate it as though
setup succeeded. Keep any existing successful environment untouched.

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

## Runnable integrated lab

Start with [labs/ticket-api/README.md](labs/ticket-api/README.md) for the coherent
PostgreSQL-backed ticket app, local-only signed identity fixture, migration,
transactional outbox/inbox worker and actual regression suite. Its
[stage map and exercise checks](labs/ticket-api/LABS.md) distinguish implemented
coverage from packaging/provider/restore work still requiring verification.
Original lesson downloads remain intact as historical teaching references, not
an instruction to merge incompatible preview routes into the integrated app.

## Curriculum

### 1. Opening orientation

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)

### 2. Stage 1: FastAPI foundations

- [2. ASGI and request flow](modules/02/lessons/02-asgi-and-request-flow/README.md)
- [3. Routes and schemas](modules/02/lessons/03-routes-and-schemas/README.md)
- [4. Dependency injection](modules/02/lessons/04-dependency-injection/README.md)
- [5. Project setup](modules/02/lessons/05-project-setup/README.md)
- [6. Guided build: FastAPI foundations](modules/02/lessons/06-guided-build-fastapi-foundations/README.md)
- [7. Challenge and review: FastAPI foundations](modules/02/lessons/07-challenge-and-review-fastapi-foundations/README.md)

### 3. Stage 2: Data contracts and errors

- [8. Pydantic validation](modules/03/lessons/08-pydantic-validation/README.md)
- [9. Endpoint behavior](modules/03/lessons/09-endpoint-behavior/README.md)
- [10. Exception handling](modules/03/lessons/10-exception-handling/README.md)
- [11. OpenAPI review](modules/03/lessons/11-openapi-review/README.md)
- [12. Guided build: Data contracts and errors](modules/03/lessons/12-guided-build-data-contracts-and-errors/README.md)
- [13. Challenge and review: Data contracts and errors](modules/03/lessons/13-challenge-and-review-data-contracts-and-errors/README.md)

### 4. Stage 3: Persistence and migrations

- [14. SQLAlchemy models](modules/04/lessons/14-sqlalchemy-models/README.md)
- [15. Session lifetime](modules/04/lessons/15-session-lifetime/README.md)
- [16. Alembic migrations](modules/04/lessons/16-alembic-migrations/README.md)
- [17. Transactions](modules/04/lessons/17-transactions/README.md)
- [18. Guided build: Persistence and migrations](modules/04/lessons/18-guided-build-persistence-and-migrations/README.md)
- [19. Challenge and review: Persistence and migrations](modules/04/lessons/19-challenge-and-review-persistence-and-migrations/README.md)

### 5. Stage 4: Identity and permissions

- [20. Authentication integration](modules/05/lessons/20-authentication-integration/README.md)
- [21. Authorization dependencies](modules/05/lessons/21-authorization-dependencies/README.md)
- [22. Session or token lifecycle](modules/05/lessons/22-session-or-token-lifecycle/README.md)
- [23. Sensitive configuration](modules/05/lessons/23-sensitive-configuration/README.md)
- [24. Guided build: Identity and permissions](modules/05/lessons/24-guided-build-identity-and-permissions/README.md)
- [25. Challenge and review: Identity and permissions](modules/05/lessons/25-challenge-and-review-identity-and-permissions/README.md)

### 6. Stage 5: Background work and reliability

- [26. Lightweight background tasks](modules/06/lessons/26-lightweight-background-tasks/README.md)
- [27. Durable work boundary](modules/06/lessons/27-durable-work-boundary/README.md)
- [28. Idempotency](modules/06/lessons/28-idempotency/README.md)
- [29. Timeouts and retries](modules/06/lessons/29-timeouts-and-retries/README.md)
- [30. Guided build: Background work and reliability](modules/06/lessons/30-guided-build-background-work-and-reliability/README.md)
- [31. Challenge and review: Background work and reliability](modules/06/lessons/31-challenge-and-review-background-work-and-reliability/README.md)

### 7. Stage 6: Testing and diagnostics

- [32. pytest fixtures](modules/07/lessons/32-pytest-fixtures/README.md)
- [33. Dependency overrides](modules/07/lessons/33-dependency-overrides/README.md)
- [34. Integration tests](modules/07/lessons/34-integration-tests/README.md)
- [35. Structured logging](modules/07/lessons/35-structured-logging/README.md)
- [36. Guided build: Testing and diagnostics](modules/07/lessons/36-guided-build-testing-and-diagnostics/README.md)
- [37. Challenge and review: Testing and diagnostics](modules/07/lessons/37-challenge-and-review-testing-and-diagnostics/README.md)

### 8. Stage 7: Containers and deployment

- [38. Container packaging](modules/08/lessons/38-container-packaging/README.md)
- [39. Runtime configuration](modules/08/lessons/39-runtime-configuration/README.md)
- [40. Migration and startup order](modules/08/lessons/40-migration-and-startup-order/README.md)
- [41. Health and shutdown](modules/08/lessons/41-health-and-shutdown/README.md)
- [42. Guided build: Containers and deployment](modules/08/lessons/42-guided-build-containers-and-deployment/README.md)
- [43. Challenge and review: Containers and deployment](modules/08/lessons/43-challenge-and-review-containers-and-deployment/README.md)

### 9. Stage 8: Capstone recovery exercise

- [44. Failure scenarios](modules/09/lessons/44-failure-scenarios/README.md)
- [45. Restore and rollback](modules/09/lessons/45-restore-and-rollback/README.md)
- [46. Handover](modules/09/lessons/46-handover/README.md)
- [47. Review](modules/09/lessons/47-review/README.md)
- [48. Guided build: Capstone recovery exercise](modules/09/lessons/48-guided-build-capstone-recovery-exercise/README.md)
- [49. Challenge and review: Capstone recovery exercise](modules/09/lessons/49-challenge-and-review-capstone-recovery-exercise/README.md)
