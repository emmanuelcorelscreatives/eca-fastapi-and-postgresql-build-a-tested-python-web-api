from contextvars import ContextVar
import json
import logging
import sys
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        fields = {
            "level": record.levelname,
            "event": record.getMessage(),
            "request_id": request_id_var.get(),
        }
        for key in ("method", "route", "status_code", "component", "error_kind"):
            value = getattr(record, key, None)
            if value is not None:
                fields[key] = value
        return json.dumps(fields)


logger = logging.getLogger("ticket_api")
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)

app = FastAPI()


@app.middleware("http")
async def correlate(request: Request, call_next):
    token = request_id_var.set(uuid4().hex)
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id_var.get()
        matched_route = request.scope.get("route")
        route = matched_route.path if matched_route is not None else "unmatched"
        logger.info(
            "request_complete",
            extra={
                "method": request.method,
                "route": route,
                "status_code": response.status_code,
            },
        )
        return response
    finally:
        request_id_var.reset(token)


def load_ticket(ticket_id: int, simulate_failure: bool) -> dict:
    if simulate_failure:
        raise OSError("simulated storage failure")
    return {"id": ticket_id, "status": "open"}


@app.get("/tickets/{ticket_id}")
async def read_ticket(ticket_id: int, simulate_failure: bool = False):
    try:
        return load_ticket(ticket_id, simulate_failure)
    except OSError as exc:
        logger.error(
            "ticket_lookup_failed",
            extra={
                "component": "ticket_store",
                "error_kind": type(exc).__name__,
            },
        )
        raise HTTPException(
            status_code=503, detail="Ticket storage unavailable"
        ) from None
