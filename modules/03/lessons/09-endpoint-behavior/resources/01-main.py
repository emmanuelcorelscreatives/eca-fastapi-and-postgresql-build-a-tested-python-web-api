FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 9: Endpoint behavior
Resource: main.py
Purpose: Runnable, fixed-data example for following the endpoint behavior demonstration.

from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI()

TicketStatus = Literal["open", "closed"]


class TicketCreate(BaseModel):
    subject: str
    status: TicketStatus = "open"


class Ticket(BaseModel):
    id: int
    subject: str
    status: TicketStatus


class TicketPage(BaseModel):
    items: list[Ticket]
    total: int
    offset: int
    limit: int


tickets = [
    Ticket(id=101, subject="Printer offline", status="open"),
    Ticket(id=102, subject="Password reset", status="closed"),
    Ticket(id=103, subject="VPN connection", status="open"),
    Ticket(id=104, subject="Slow dashboard", status="open"),
]


@app.get("/tickets", response_model=TicketPage)
async def list_tickets(
    status: TicketStatus | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=50)] = 2,
):
    matches = [
        ticket for ticket in tickets
        if status is None or ticket.status == status
    ]
    matches.sort(key=lambda ticket: ticket.id)
    return TicketPage(
        items=matches[offset : offset + limit],
        total=len(matches),
        offset=offset,
        limit=limit,
    )


@app.post("/tickets", response_model=Ticket, status_code=201)
async def create_ticket(payload: TicketCreate):
    new_id = max((ticket.id for ticket in tickets), default=100) + 1
    created = Ticket(
        id=new_id,
        subject=payload.subject,
        status=payload.status,
    )
    tickets.append(created)
    return created


@app.get("/tickets/{ticket_id}", response_model=Ticket)
async def get_ticket(ticket_id: int):
    ticket = next((item for item in tickets if item.id == ticket_id), None)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


Verified course plan date: 2026-11-03