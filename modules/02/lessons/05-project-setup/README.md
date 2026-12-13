# 5. Project setup

[Course index](../../../../README.md)

## Learning objective

Record a tested dependency combination and provide repeatable local setup and run commands.

## Materials

Before the saved setup commands, follow the [complete-project acquisition and Ubuntu venv prerequisites](../../../../README.md#get-the-complete-project-and-prepare-ubuntu). Ubuntu 24.04 needs the matching `python3-venv` or `python3.12-venv` package before creating a Python 3.12 environment. The lesson's original downloads below remain unchanged.

- [requirements.in](resources/01-requirements.in.txt) — Direct package pins for the demonstrated Python 3.12 setup. Release and platform records for the selected components: ([pypi.org](https://pypi.org/project/fastapi/?utm_source=openai))
- [tests/test_environment.py](resources/02-tests-test_environment.py) — Runnable local checks of installed direct-package versions and imports; these tests do not connect to PostgreSQL.
- [Local setup and environment record](resources/03-Local-setup-and-environment-record.txt) — Repeatable Linux commands, a Windows PowerShell alternative, and templates for the files that preserve the local setup. Python environment, pip-check, snapshot, PostgreSQL-version, and Uvicorn command behavior: ([docs.python.org](https://docs.python.org/3/library/venv.html?utm_source=openai))

## Check your understanding

A recorded environment gives the project a reproducible starting point.

## Next lesson

Next, assemble the foundation pieces into a running ticket API skeleton.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [test_environment.py](practice/tests/test_environment.py)
