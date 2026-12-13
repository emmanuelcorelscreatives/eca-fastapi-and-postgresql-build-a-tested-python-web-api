FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 5: Project setup
Resource: tests/test_environment.py
Purpose: Runnable local checks of installed direct-package versions and imports; these tests do not connect to PostgreSQL.

from importlib import import_module
from importlib.metadata import version

import pytest


@pytest.mark.parametrize(
    ("package", "expected"),
    [
        ("fastapi", "0.162.0"),
        ("pydantic", "2.14.2"),
        ("SQLAlchemy", "2.0.55"),
        ("alembic", "1.20.1"),
        ("psycopg", "3.3.6"),
        ("psycopg-binary", "3.3.6"),
        ("uvicorn", "0.54.0"),
        ("pytest", "9.2.0"),
        ("httpx", "0.28.1"),
    ],
)
def test_installed_version(package: str, expected: str) -> None:
    assert version(package) == expected


@pytest.mark.parametrize(
    "module",
    ["fastapi", "pydantic", "sqlalchemy", "alembic", "psycopg", "uvicorn", "pytest", "httpx"],
)
def test_import(module: str) -> None:
    import_module(module)


Verified course plan date: 2026-11-03