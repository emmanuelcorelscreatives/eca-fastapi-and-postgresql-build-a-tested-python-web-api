FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 10: Exception handling
Resource: main.py
Purpose: Complete runnable exception-handling example from the lesson.

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI(debug=False)
logger = logging.getLogger("uvicorn.error")


class TicketStoreUnavailable(Exception):
    pass


def load_ticket(ticket_id: int):
    if ticket_id == 2:
        raise RuntimeError("ticket store connection failed")
    return {1: {"id": 1, "title": "Printer is offline"}}.get(ticket_id)


@app.exception_handler(TicketStoreUnavailable)
async def store_unavailable(request: Request, exc: TicketStoreUnavailable):
    return JSONResponse(
        status_code=503,
        content={
            "error": "ticket_store_unavailable",
            "detail": "Ticket lookup is temporarily unavailable. Try again later.",
        },
    )


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    try:
        ticket = load_ticket(ticket_id)
    except RuntimeError as exc:
        logger.exception("Ticket lookup failed for ticket %s", ticket_id)
        raise TicketStoreUnavailable() from exc
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


Verified course plan date: 2026-11-03