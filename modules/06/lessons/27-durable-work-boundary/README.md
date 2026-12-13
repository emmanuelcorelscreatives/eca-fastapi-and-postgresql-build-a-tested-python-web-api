# 27. Durable work boundary

[Course index](../../../../README.md)

## Learning objective

Design a queue-backed notification path using the supplied worker scaffold.

## Materials

Start with the [offline Stage 5 companion](../../../../labs/ticket-api/reliability/README.md) for this lesson’s runnable fixture and worked check. The downloads below are original references; any service-based commands there are not needed for the offline path.

- [durable_demo.sql](resources/01-durable_demo.sql) — Run the PostgreSQL handoff demonstration one section at a time in psql, using a training database.
- [worker_boundary.py](resources/02-worker_boundary.py) — Show the small worker interface to connect to database claim and acknowledgement operations and a notification adapter.

## Check your understanding

Important work needs a recoverable handoff beyond the request process.

## Next lesson

Next, account for requests and notification jobs that arrive more than once.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [worker_boundary.py](practice/worker_boundary.py)
