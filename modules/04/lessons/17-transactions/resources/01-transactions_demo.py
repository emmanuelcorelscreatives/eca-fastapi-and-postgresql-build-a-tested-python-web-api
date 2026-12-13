FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 17: Transactions
Resource: transactions_demo.py
Purpose: A runnable, isolated PostgreSQL transaction exercise that checks stored state after a failed and a successful two-write ticket update.

import os

from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

engine = create_engine(os.environ["DATABASE_URL"])

with engine.connect() as conn:
    conn.execute(text("""
        CREATE TEMP TABLE tx_ticket (
            id integer PRIMARY KEY,
            status text NOT NULL
        ) ON COMMIT PRESERVE ROWS
    """))
    conn.execute(text("""
        CREATE TEMP TABLE tx_comment (
            id integer PRIMARY KEY,
            ticket_id integer NOT NULL REFERENCES tx_ticket(id),
            body text NOT NULL
        ) ON COMMIT PRESERVE ROWS
    """))
    conn.execute(text(
        "INSERT INTO tx_ticket (id, status) VALUES (1, 'open')"
    ))
    conn.commit()

    def show(label):
        with Session(bind=conn) as inspect:
            status = inspect.execute(text(
                "SELECT status FROM tx_ticket WHERE id = 1"
            )).scalar_one()
            comments = inspect.execute(text(
                "SELECT body FROM tx_comment WHERE ticket_id = 1 ORDER BY id"
            )).scalars().all()
            print(label, "status:", status, "comments:", comments)

    show("Before")

    with Session(bind=conn) as session:
        try:
            with session.begin():
                session.execute(
                    text("UPDATE tx_ticket SET status = :status WHERE id = :id"),
                    {"status": "resolved", "id": 1},
                )
                inside_status = session.execute(text(
                    "SELECT status FROM tx_ticket WHERE id = 1"
                )).scalar_one()
                print("Inside transaction", "status:", inside_status)
                session.execute(
                    text(
                        "INSERT INTO tx_comment (id, ticket_id, body) "
                        "VALUES (:id, :ticket_id, :body)"
                    ),
                    {"id": 10, "ticket_id": 1, "body": None},
                )
        except IntegrityError:
            print("Comment insert failed; transaction rolled back.")

    show("After failed update")

    with Session(bind=conn) as session:
        with session.begin():
            session.execute(
                text("UPDATE tx_ticket SET status = :status WHERE id = :id"),
                {"status": "resolved", "id": 1},
            )
            session.execute(
                text(
                    "INSERT INTO tx_comment (id, ticket_id, body) "
                    "VALUES (:id, :ticket_id, :body)"
                ),
                {"id": 10, "ticket_id": 1, "body": "Resolution explained"},
            )

    show("After successful update")


Verified course plan date: 2026-11-03