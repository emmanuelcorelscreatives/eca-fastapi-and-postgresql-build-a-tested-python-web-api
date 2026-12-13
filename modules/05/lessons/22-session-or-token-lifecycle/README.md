# 22. Session or token lifecycle

[Course index](../../../../README.md)

## Learning objective

Reject an expired or otherwise invalid session or token explicitly.

## Materials

- [Authentication lifecycle implementation](resources/01-Authentication-lifecycle-implementation.txt) — A complete reference implementation for explicit missing, expired, and invalid bearer-token rejection in the course project.
- [Token lifecycle request probe](resources/02-Token-lifecycle-request-probe.txt) — Creates active and invalid demonstration credentials, calls the existing protected route, and checks the observable rejection contract without printing secrets or complete tokens.
- [Lifecycle verification commands](resources/03-Lifecycle-verification-commands.txt) — Runs the focused lifecycle probe from the project root with the project’s recorded Python environment.
- [Credential lifecycle review](resources/04-Credential-lifecycle-review.txt) — A concise review list for confirming that the authentication boundary rejects expired and otherwise invalid credentials consistently.

## Check your understanding

Credentials have a defined end of validity and a visible rejection path.

## Next lesson

Next, keep authentication secrets out of shared project artifacts.
