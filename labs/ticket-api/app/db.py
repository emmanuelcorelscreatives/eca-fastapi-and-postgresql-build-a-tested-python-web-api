import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass


def make_engine(url):
    if not url.startswith("postgresql+psycopg://"):
        raise ValueError("This lab requires a dedicated PostgreSQL database")
    return create_engine(url, pool_pre_ping=True)


def configured_engine():
    return make_engine(os.environ["DATABASE_URL"])
