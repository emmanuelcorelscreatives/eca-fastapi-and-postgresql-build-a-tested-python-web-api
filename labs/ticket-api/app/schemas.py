from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class TicketCreate(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)

class TicketPublic(TicketCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    requester_id: int
    agent_id: int | None
    status: Literal['open','in_progress','resolved']

class StatusUpdate(BaseModel):
    status: Literal['open','in_progress','resolved']

class Assignment(BaseModel):
    agent_id: int

class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)

class CommentPublic(CommentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    author_id: int
