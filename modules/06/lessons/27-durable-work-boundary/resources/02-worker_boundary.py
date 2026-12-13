FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 27: Durable work boundary
Resource: worker_boundary.py
Purpose: Show the small worker interface to connect to database claim and acknowledgement operations and a notification adapter.

from collections.abc import Callable
from typing import Any


def run_once(
    claim_one: Callable[[], dict[str, Any] | None],
    send_notification: Callable[[dict[str, Any]], None],
    acknowledge: Callable[[int, str], bool],
) -> bool:
    """Process one available job using separately supplied adapters.

    claim_one commits the database claim before returning a job containing
    id, ticket_id, and claim_token. send_notification raises if its call
    does not report success. acknowledge commits a conditional update and
    returns True only when it updates this claim's row.
    """
    job = claim_one()
    if job is None:
        return False
    send_notification(job)
    return acknowledge(job["id"], job["claim_token"])


# Connect these three adapters to the course application's database and
# notification service. This function does not start a worker process or
# send a notification on its own.

Verified course plan date: 2026-11-03