"""One fresh local run; refuses non-socket URLs and nonempty ticket workflows."""
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

# Running `python -m packaging.replay` would require a package named packaging,
# which conflicts with a dependency. Resolve the checked-out lab root explicitly.
LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from app import local
from app.db import configured_engine
from app.models import IdempotencyRecord, InboxNotification, OutboxEvent, Ticket


def main():
    url = make_url(os.environ['DATABASE_URL'])
    socket = url.query.get('host', '')
    if (url.drivername != 'postgresql+psycopg' or url.host or url.port or url.password
            or set(url.query) != {'host'} or not isinstance(socket, str)
            or not socket.startswith('/') or ',' in socket or not url.database
            or url.database in {'postgres', 'template0', 'template1'}):
        raise SystemExit('Only a dedicated disposable Unix-socket training database is supported')
    # These checks are not authorization to use an arbitrary Unix socket. Verify
    # the private sandbox and ownership before any setup or replay commands.
    engine = configured_engine()
    try:
        with Session(engine) as db:
            for model in (Ticket, IdempotencyRecord, OutboxEvent, InboxNotification):
                if db.scalar(select(model.id).limit(1)) is not None:
                    raise SystemExit('Workflow tables are not empty; allocate a fresh sandbox database')
    finally:
        engine.dispose()
    token = subprocess.check_output(
        [sys.executable, '-m', 'app.local', 'token', '--subject', 'alice'], cwd=LAB,
        text=True, timeout=15).strip()
    headers = {'Authorization': f'Bearer {token}', 'Idempotency-Key': uuid4().hex}
    payload = {'title': 'Printer offline', 'description': 'Synthetic queue issue'}
    with TestClient(local.app()) as client:
        live = client.get('/health')
        ready = client.get('/ready')
        assert (live.status_code, live.json()) == (200, {'status': 'ok'})
        assert (ready.status_code, ready.json()) == (200, {'status': 'ready'})
        operation = client.get('/openapi.json').json()['paths']['/tickets']['post']
        assert {'200', '201', '409'} <= set(operation['responses'])
        first = client.post('/tickets', headers=headers, json=payload)
        replay = client.post('/tickets', headers=headers, json=payload)
        conflict = client.post('/tickets', headers=headers, json=payload | {'title': 'Changed'})
        assert (first.status_code, replay.status_code, conflict.status_code) == (201, 200, 409)
        ticket_id = first.json()['id']
        assert replay.json()['id'] == ticket_id
    with TestClient(local.app()) as client:
        read = client.get(f'/tickets/{ticket_id}', headers=headers)
        assert read.status_code == 200 and read.json()['title'] == payload['title']
    print('health=200 ready=200 create=201 replay=200 conflict=409 persisted_get=200')


if __name__ == '__main__':
    main()
