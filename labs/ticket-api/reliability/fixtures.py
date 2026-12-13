"""Synthetic lesson fixtures only: one process, no external services or filesystem DB."""
from contextlib import closing
from dataclasses import dataclass, field
from hashlib import sha256
import json
import sqlite3

from fastapi import BackgroundTasks, FastAPI


def hint_app() -> FastAPI:
    app = FastAPI()
    hints: dict[int, str] = {}

    def warm(ticket_id: int) -> None:
        hints[ticket_id] = f'Ticket {ticket_id} quick hint'

    @app.post('/demo/tickets/{ticket_id}/warm')
    def request_hint(ticket_id: int, background_tasks: BackgroundTasks):
        background_tasks.add_task(warm, ticket_id)
        return {'ticket_id': ticket_id, 'hint_requested': True}

    @app.get('/demo/tickets/{ticket_id}/hint')
    def read_hint(ticket_id: int):
        return {'ticket_id': ticket_id, 'hint': hints.get(ticket_id)}

    return app


@dataclass
class LeaseFixture:
    """Single fake pending job; ticks are controlled by the exercise, not wall time."""
    tick: int = 0
    leased_until: int = 0
    generation: int = 0
    done: bool = False
    simulated_sends: list[int] = field(default_factory=list)

    def claim(self):
        if self.done or self.tick < self.leased_until:
            return None
        self.generation += 1
        self.leased_until = self.tick + 2
        return {'id': 1, 'ticket_id': 101, 'claim_token': f'claim-{self.generation}'}

    def send(self, job):
        self.simulated_sends.append(job['ticket_id'])

    def acknowledge(self, job_id, claim_token):
        if (self.done or self.generation == 0 or job_id != 1
                or self.tick >= self.leased_until or claim_token != f'claim-{self.generation}'):
            return False
        self.done = True
        return True


class SimulatedInterruption(Exception):
    pass


def workflow_db():
    """Returned connection is owned by caller; use contextlib.closing."""
    db = sqlite3.connect(':memory:')
    db.executescript('''
        PRAGMA foreign_keys = ON;
        CREATE TABLE ticket(id INTEGER PRIMARY KEY, requester TEXT, title TEXT, description TEXT);
        CREATE TABLE reservation(requester TEXT, key TEXT, digest TEXT, ticket_id INTEGER REFERENCES ticket,
                                 PRIMARY KEY(requester, key));
        CREATE TABLE outbox(event_id TEXT PRIMARY KEY, ticket_id INTEGER NOT NULL REFERENCES ticket,
                            delivered INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE inbox(event_id TEXT PRIMARY KEY REFERENCES outbox);
    ''')
    return db


def create_ticket(db, requester, key, *, title, description, interrupt=False):
    """Sequential model for lesson 28 and the transaction boundary from lesson 30."""
    payload = {'title': title.strip(), 'description': description.strip()}
    digest = sha256(json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    with db:
        reserved = db.execute('INSERT INTO reservation VALUES (?, ?, ?, NULL) '
                              'ON CONFLICT(requester, key) DO NOTHING', (requester, key, digest))
        if reserved.rowcount == 0:
            saved, ticket_id = db.execute('SELECT digest, ticket_id FROM reservation '
                                          'WHERE requester=? AND key=?', (requester, key)).fetchone()
            return (200, ticket_id) if saved == digest else (409, None)
        ticket_id = db.execute('INSERT INTO ticket(requester, title, description) VALUES (?, ?, ?)',
                               (requester, payload['title'], payload['description'])).lastrowid
        db.execute('UPDATE reservation SET ticket_id=? WHERE requester=? AND key=?',
                   (ticket_id, requester, key))
        if interrupt:
            raise SimulatedInterruption('before outbox insert')
        db.execute('INSERT INTO outbox(event_id,ticket_id) VALUES (?,?)',
                   (f'ticket-{ticket_id}-created', ticket_id))
        return 201, ticket_id


def deliver_once(db, *, interrupt=False):
    """Atomic fixture inbox effect + acknowledgement, not a network notification."""
    with db:
        event = db.execute('SELECT event_id FROM outbox WHERE delivered=0 ORDER BY ticket_id LIMIT 1').fetchone()
        if event is None:
            return False
        db.execute('INSERT INTO inbox VALUES (?) ON CONFLICT(event_id) DO NOTHING', event)
        if interrupt:
            raise SimulatedInterruption('before delivery commit')
        db.execute('UPDATE outbox SET delivered=1 WHERE event_id=?', event)
        return True


def review_trace():
    """Lesson 31's intentionally unprotected example, isolated from the workflow model."""
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript("CREATE TABLE job(state TEXT); INSERT INTO job VALUES ('pending');"
                         'CREATE TABLE effect(event_id TEXT);')
        trace = []

        def observe(label):
            state, count = db.execute('SELECT state, (SELECT count(*) FROM effect) FROM job').fetchone()
            trace.append((label, state, count))

        db.execute("UPDATE job SET state='working'")
        db.rollback()
        observe('interrupted claim')
        with db:
            db.execute("INSERT INTO effect VALUES ('ticket-101-created')")
        observe('unprotected first effect')
        with db:
            db.execute("INSERT INTO effect VALUES ('ticket-101-created')")
        observe('unprotected replay')
        with db:
            db.execute('DELETE FROM effect')
            db.execute('CREATE UNIQUE INDEX one_effect_per_event ON effect(event_id)')
        for label in ('protected first effect', 'protected replay', 'extra replay'):
            with db:
                db.execute("INSERT INTO effect VALUES ('ticket-101-created') ON CONFLICT(event_id) DO NOTHING")
            observe(label)
            if label == 'protected replay':
                with db:
                    db.execute("UPDATE job SET state='delivered'")
                observe('acknowledged')
        return trace


if __name__ == '__main__':
    for label, state, count in review_trace():
        print(f'{label}: {state} / {count}')
