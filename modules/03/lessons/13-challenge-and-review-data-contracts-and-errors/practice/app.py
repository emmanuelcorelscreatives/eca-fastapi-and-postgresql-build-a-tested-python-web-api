from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class TicketCreate(BaseModel):
    title: str
    description: str


class TicketPublic(BaseModel):
    id: int
    title: str
    description: str


class TicketInternal(TicketPublic):
    internal_note: str


ticket = {
    "id": 7,
    "title": "Printer offline",
    "description": "Third floor",
    "internal_note": "Escalate after triage",
}


@app.post("/tickets", response_model=TicketPublic, status_code=201)
def create_ticket(payload: TicketCreate):
    return {**ticket, "title": payload.title, "description": payload.description}


@app.get("/tickets", response_model=list[TicketPublic])
def list_tickets():
    return [ticket]


@app.get("/tickets/{ticket_id}", response_model=TicketInternal)
def get_ticket(ticket_id: int):
    if ticket_id != ticket["id"]:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
