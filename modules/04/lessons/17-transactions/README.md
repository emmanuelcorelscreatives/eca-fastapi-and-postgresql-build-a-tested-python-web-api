# 17. Transactions

[Course index](../../../../README.md)

## Learning objective

Roll back a multi-step ticket update when one operation fails.

## Materials

- [transactions_demo.py](resources/01-transactions_demo.py) — A runnable, isolated PostgreSQL transaction exercise that checks stored state after a failed and a successful two-write ticket update.

## Check your understanding

A failed business operation must not leave half of its update behind.

## Next lesson

Next, connect models, migrations and seeded data to the ticket API.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [transactions_demo.py](practice/transactions_demo.py)
