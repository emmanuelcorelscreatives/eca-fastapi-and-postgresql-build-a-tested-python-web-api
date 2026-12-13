# 4. Dependency injection

[Course index](../../../../README.md)

## Learning objective

Define dependencies that provide configuration and database access with explicit lifetimes.

## Materials

- [main.py](resources/01-main.py) — Complete read-only example showing application-owned settings and engine alongside a request-owned database session.
- [Dependency lifetime run sheet](resources/02-Dependency-lifetime-run-sheet.txt) — Run the example in a working FastAPI and SQLAlchemy environment and inspect its observable lifetimes.

## Check your understanding

Dependencies make resource ownership visible at the point of use.

## Next lesson

Next, record a compatible environment and make its commands repeatable.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [main.py](practice/main.py)
