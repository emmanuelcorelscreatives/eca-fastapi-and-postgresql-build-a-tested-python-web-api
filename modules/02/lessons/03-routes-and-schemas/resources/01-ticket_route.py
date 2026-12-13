FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 3: Routes and schemas
Resource: ticket_route.py
Purpose: Complete reference implementation for the typed ticket request and response route.

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class TicketCreate(BaseModel):
    title: str
    description: str


class TicketResponse(BaseModel):
    id: int
    title: str
    description: str


@app.post("/tickets", response_model=TicketResponse)
async def create_ticket(ticket: TicketCreate) -> TicketResponse:
    return TicketResponse(
        id=1,
        title=ticket.title,
        description=ticket.description,
    )


Verified course plan date: 2026-11-03