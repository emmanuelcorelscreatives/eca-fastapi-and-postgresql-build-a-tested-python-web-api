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


