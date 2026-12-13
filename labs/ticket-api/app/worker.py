"""In-app inbox only: no network delivery and no exactly-once external claim."""
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from .models import InboxNotification, OutboxEvent


def deliver_once(engine, *, fail_before_commit=False):
    with Session(engine) as db, db.begin():
        event = db.scalar(select(OutboxEvent).where(OutboxEvent.delivered_at.is_(None))
                          .order_by(OutboxEvent.created_at, OutboxEvent.id).limit(1)
                          .with_for_update(skip_locked=True))
        if event is None:
            return False
        db.execute(insert(InboxNotification).values(
            event_id=event.id, ticket_id=event.ticket_id, requester_id=event.requester_id,
            body=f'Ticket {event.ticket_id} was created.'
        ).on_conflict_do_nothing(index_elements=['event_id']))
        if fail_before_commit:
            raise RuntimeError('Simulated interruption before commit')
        event.delivered_at = datetime.now(timezone.utc)
    return True


if __name__ == '__main__':
    from .db import configured_engine
    engine = configured_engine()
    try:
        print(f'processed={int(deliver_once(engine))}')
    finally:
        engine.dispose()
