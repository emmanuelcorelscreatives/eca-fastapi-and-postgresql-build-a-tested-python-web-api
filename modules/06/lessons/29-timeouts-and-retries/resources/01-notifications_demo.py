FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 29: Timeouts and retries
Resource: notifications_demo.py
Purpose: Complete runnable demonstration of bounded notification attempts and retained failure context.

from __future__ import annotations

import asyncio
import json
from dataclasses import asdict, dataclass
from time import perf_counter

import httpx


MAX_ATTEMPTS = 3
ATTEMPT_DEADLINE_SECONDS = 4.0
MAX_RETRY_DELAY_SECONDS = 2.0
HTTP_TIMEOUT = httpx.Timeout(
    connect=2.0,
    read=3.0,
    write=3.0,
    pool=1.0,
)
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


@dataclass(frozen=True)
class AttemptFailure:
    attempt: int
    error_type: str
    status_code: int | None
    retryable: bool
    provider_request_id: str | None
    elapsed_ms: int


@dataclass(frozen=True)
class DeliveryOutcome:
    delivered: bool
    notification_id: str
    ticket_id: int
    provider: str
    operation: str
    attempts: int
    failures: tuple[AttemptFailure, ...]


def retry_delay_seconds(
    attempt: int,
    response: httpx.Response | None,
) -> float:
    if response is not None:
        value = response.headers.get("Retry-After")
        if value is not None and value.isdigit():
            return min(float(value), MAX_RETRY_DELAY_SECONDS)

    exponential_delay = 0.25 * (2 ** (attempt - 1))
    return min(exponential_delay, MAX_RETRY_DELAY_SECONDS)


async def deliver_notification(
    client: httpx.AsyncClient,
    *,
    notification_id: str,
    ticket_id: int,
    payload: dict[str, object],
) -> DeliveryOutcome:
    provider = "training-notifier"
    operation = "POST /v1/notifications"
    failures: list[AttemptFailure] = []

    for attempt in range(1, MAX_ATTEMPTS + 1):
        response: httpx.Response | None = None
        started = perf_counter()

        try:
            async with asyncio.timeout(ATTEMPT_DEADLINE_SECONDS):
                response = await client.post(
                    "/v1/notifications",
                    json=payload,
                    headers={"Idempotency-Key": notification_id},
                    timeout=HTTP_TIMEOUT,
                )
        except TimeoutError:
            failure = AttemptFailure(
                attempt=attempt,
                error_type="AttemptDeadlineExceeded",
                status_code=None,
                retryable=True,
                provider_request_id=None,
                elapsed_ms=int((perf_counter() - started) * 1000),
            )
        except httpx.TransportError as exc:
            failure = AttemptFailure(
                attempt=attempt,
                error_type=type(exc).__name__,
                status_code=None,
                retryable=True,
                provider_request_id=None,
                elapsed_ms=int((perf_counter() - started) * 1000),
            )
        else:
            if 200 <= response.status_code < 300:
                return DeliveryOutcome(
                    delivered=True,
                    notification_id=notification_id,
                    ticket_id=ticket_id,
                    provider=provider,
                    operation=operation,
                    attempts=attempt,
                    failures=tuple(failures),
                )

            retryable = response.status_code in RETRYABLE_STATUS_CODES
            failure = AttemptFailure(
                attempt=attempt,
                error_type="HTTPStatus",
                status_code=response.status_code,
                retryable=retryable,
                provider_request_id=response.headers.get("X-Request-ID"),
                elapsed_ms=int((perf_counter() - started) * 1000),
            )

        failures.append(failure)

        if not failure.retryable or attempt == MAX_ATTEMPTS:
            break

        await asyncio.sleep(retry_delay_seconds(attempt, response))

    return DeliveryOutcome(
        delivered=False,
        notification_id=notification_id,
        ticket_id=ticket_id,
        provider=provider,
        operation=operation,
        attempts=attempt,
        failures=tuple(failures),
    )


provider_state = {"calls": 0}


async def demo_provider(request: httpx.Request) -> httpx.Response:
    provider_state["calls"] += 1
    call = provider_state["calls"]

    if call == 1:
        return httpx.Response(
            503,
            headers={
                "Retry-After": "0",
                "X-Request-ID": "provider-503-a",
            },
            request=request,
        )

    if call == 2:
        raise httpx.ReadTimeout(
            "The demonstration provider stalled.",
            request=request,
        )

    return httpx.Response(
        503,
        headers={"X-Request-ID": "provider-503-c"},
        request=request,
    )


async def main() -> None:
    transport = httpx.MockTransport(demo_provider)

    async with httpx.AsyncClient(
        base_url="https://notify.example",
        transport=transport,
    ) as client:
        outcome = await deliver_notification(
            client,
            notification_id="notification-ticket-184-created",
            ticket_id=184,
            payload={
                "ticket_id": 184,
                "channel": "email",
            },
        )

    print(json.dumps(asdict(outcome), indent=2))


if __name__ == "__main__":
    asyncio.run(main())


Verified course plan date: 2026-11-03