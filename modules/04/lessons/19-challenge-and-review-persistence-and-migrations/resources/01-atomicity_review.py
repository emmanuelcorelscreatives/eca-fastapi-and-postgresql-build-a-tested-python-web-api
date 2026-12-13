FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 19: Challenge and review: Persistence and migrations
Resource: atomicity_review.py
Purpose: Run a disposable PostgreSQL ticket-update failure check, compare persisted states, and contrast a premature commit with one transaction around both writes.

import argparse
import os
from uuid import uuid4

from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    insert,
    select,
    update,
)
from sqlalchemy.orm import Session


FAILURE_INPUT = "injected after ticket status write, before comment insert"


class InjectedFailure(Exception):
    pass


def seed(engine, tickets, comments):
    with Session(engine) as session, session.begin():
        session.execute(insert(tickets).values(id=101, status="open"))
        session.execute(
            insert(comments).values(id=1, ticket_id=101, body="opened")
        )


def snapshot(engine, tickets, comments):
    # A separate session reads persisted state, not the update session's objects.
    with Session(engine) as session:
        status = session.scalar(
            select(tickets.c.status).where(tickets.c.id == 101)
        )
        bodies = tuple(
            session.scalars(
                select(comments.c.body)
                .where(comments.c.ticket_id == 101)
                .order_by(comments.c.id)
            ).all()
        )
        return status, bodies


def run_update(engine, tickets, comments, *, fail, mode):
    with Session(engine) as session:
        if mode == "broken":
            session.execute(
                update(tickets)
                .where(tickets.c.id == 101)
                .values(status="resolved")
            )
            session.commit()  # Deliberate defect: commits half the action.
            if fail:
                raise InjectedFailure(FAILURE_INPUT)
            session.execute(
                insert(comments).values(
                    id=2, ticket_id=101, body="marked resolved"
                )
            )
            session.commit()
        else:
            with session.begin():
                session.execute(
                    update(tickets)
                    .where(tickets.c.id == 101)
                    .values(status="resolved")
                )
                if fail:
                    raise InjectedFailure(FAILURE_INPUT)
                session.execute(
                    insert(comments).values(
                        id=2, ticket_id=101, body="marked resolved"
                    )
                )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("broken", "fixed"), required=True)
    args = parser.parse_args()

    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise SystemExit("Set DATABASE_URL for a disposable PostgreSQL database")

    engine = create_engine(database_url)
    if engine.dialect.name != "postgresql":
        raise SystemExit("This exercise requires PostgreSQL")

    # The generated name contains only letters, digits, and underscores.
    schema_name = f"review_{uuid4().hex}"
    metadata = MetaData(schema=schema_name)
    tickets = Table(
        "tickets",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("status", String(30), nullable=False),
    )
    comments = Table(
        "comments",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("ticket_id", Integer, ForeignKey(tickets.c.id), nullable=False),
        Column("body", String(100), nullable=False),
    )

    try:
        with engine.begin() as connection:
            connection.exec_driver_sql(f'CREATE SCHEMA "{schema_name}"')
        try:
            metadata.create_all(engine)
            seed(engine, tickets, comments)
            before = snapshot(engine, tickets, comments)
            print(f"seed / before: {before!r}")
            print(f"failure input: fail=True; {FAILURE_INPUT}")

            try:
                run_update(
                    engine, tickets, comments, fail=True, mode=args.mode
                )
            except InjectedFailure as exc:
                assert str(exc) == FAILURE_INPUT
                print(f"caught: {exc}")
            else:
                raise AssertionError("failure hook did not fire")

            after = snapshot(engine, tickets, comments)
            print(f"after failure: {after!r}")
            assert after == before, "partial ticket business update survived"

            if args.mode == "fixed":
                run_update(engine, tickets, comments, fail=False, mode=args.mode)
                after_success = snapshot(engine, tickets, comments)
                print(f"after normal update: {after_success!r}")
                assert after_success == (
                    "resolved", ("opened", "marked resolved")
                )
        finally:
            metadata.drop_all(engine)
            with engine.begin() as connection:
                connection.exec_driver_sql(f'DROP SCHEMA "{schema_name}"')
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()


Verified course plan date: 2026-11-03