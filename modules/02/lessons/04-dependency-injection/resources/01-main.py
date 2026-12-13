FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 4: Dependency injection
Resource: main.py
Purpose: Complete read-only example showing application-owned settings and engine alongside a request-owned database session.

from contextlib import asynccontextmanager
from dataclasses import dataclass
import os

from fastapi import Depends, FastAPI, Request
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session


@dataclass(frozen=True)
class Settings:
    mode: str
    database_url: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings(
        mode=os.getenv("TICKET_MODE", "local"),
        database_url=os.getenv("TICKET_DB_URL", "sqlite:///./tickets.db"),
    )
    engine = create_engine(settings.database_url)
    app.state.settings = settings
    app.state.engine = engine
    print("settings loaded")
    try:
        yield
    finally:
        engine.dispose()
        print("engine disposed")


app = FastAPI(lifespan=lifespan)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_session(request: Request):
    engine = request.app.state.engine
    try:
        with Session(engine) as session:
            print("session opened")
            yield session
    finally:
        print("session closed")


@app.get("/dependencies")
def check_dependencies(
    settings: Settings = Depends(get_settings),
    session: Session = Depends(get_session, scope="request"),
):
    session.execute(text("SELECT 1")).scalar_one()
    return {"mode": settings.mode, "database": "reachable"}


Verified course plan date: 2026-11-03