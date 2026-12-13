# 19. Challenge and review: Persistence and migrations

[Course index](../../../../README.md)

## Learning objective

Verify that an injected failure leaves no partial ticket business update.

## Materials

- [atomicity_review.py](resources/01-atomicity_review.py) — Run a disposable PostgreSQL ticket-update failure check, compare persisted states, and contrast a premature commit with one transaction around both writes.
- [failure-review-commands](resources/02-failure-review-commands.txt) — Keep the two comparison runs and their real terminal output together.

## Check your understanding

The failure check shows whether ticket updates remain all-or-nothing.

## Next lesson

Next, establish who is making each request before applying permissions.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [atomicity_review.py](practice/atomicity_review.py)
