from contextlib import closing
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import asyncio
import sys

from fastapi.testclient import TestClient
import httpx
import pytest

from fixtures import (LeaseFixture, SimulatedInterruption, create_ticket, deliver_once,
                      hint_app, review_trace, workflow_db)


def load_practice(lesson, name):
    root = Path(__file__).resolve().parents[3]
    path, = (root / 'modules/06/lessons').glob(f'{lesson}-*/practice/{name}.py')
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_lightweight_hint_is_factory_local():
    path = '/demo/tickets/42'
    with TestClient(hint_app()) as client:
        assert client.get(path+'/hint').json()['hint'] is None
        assert client.post(path+'/warm').json() == {'ticket_id': 42, 'hint_requested': True}
        assert client.get(path+'/hint').json()['hint'] == 'Ticket 42 quick hint'
    with TestClient(hint_app()) as fresh:
        assert fresh.get(path+'/hint').json()['hint'] is None


def test_real_worker_scaffold_with_fake_expiry_and_stale_claim():
    worker = load_practice('27', 'worker_boundary')
    fixture = LeaseFixture()
    first = fixture.claim()
    assert fixture.claim() is None
    fixture.tick = 2
    assert not fixture.acknowledge(first['id'], first['claim_token'])
    def send(job):
        assert job['claim_token'] != first['claim_token']
        assert not fixture.acknowledge(first['id'], first['claim_token'])
        fixture.send(job)
    assert worker.run_once(fixture.claim, send, fixture.acknowledge)
    assert fixture.simulated_sends == [101]
    assert not worker.run_once(fixture.claim, send, fixture.acknowledge)


def test_request_key_scope_conflict_and_normalization():
    with closing(workflow_db()) as db:
        def submit(user, title, key='printer-1'):
            return create_ticket(db, user, key, title=title, description='Queue paused')
        first = submit('alice', 'Printer offline')
        assert first == (201, 1)
        assert submit('alice', ' Printer offline ') == (200, 1)
        assert submit('alice', 'Scanner offline') == (409, None)
        assert submit('bob', 'Printer offline') == (201, 2)
        assert submit('alice', 'Printer offline', 'new-operation') == (201, 3)
        for table in ('ticket', 'reservation', 'outbox'):
            assert db.execute(f'SELECT count(*) FROM {table}').fetchone() == (3,)


def test_ticket_rollback_and_inbox_replay():
    with closing(workflow_db()) as db:
        body = {'title':'Printer offline', 'description':'Queue paused'}
        with pytest.raises(SimulatedInterruption, match='outbox'):
            create_ticket(db, 'alice', 'printer-1', **body, interrupt=True)
        for table in ('ticket', 'reservation', 'outbox'):
            assert db.execute(f'SELECT count(*) FROM {table}').fetchone() == (0,)
        assert create_ticket(db, 'alice', 'printer-1', **body) == (201, 1)
        with pytest.raises(SimulatedInterruption, match='delivery commit'):
            deliver_once(db, interrupt=True)
        assert db.execute('SELECT count(*) FROM inbox').fetchone() == (0,)
        assert db.execute('SELECT delivered FROM outbox').fetchone() == (0,)
        assert deliver_once(db)
        assert not deliver_once(db)
        with db:
            db.execute('UPDATE outbox SET delivered=0')  # synthetic redelivery only
        assert deliver_once(db)
        assert db.execute('SELECT count(*) FROM inbox').fetchone() == (1,)


@pytest.mark.parametrize('script,statuses,delivered', [
    ([503, 'read-timeout', 503], [503, None, 503], False),
    ([429, 202], [429], True),
    ([401], [401], False),
    (['deadline', 'deadline', 'deadline'], [None, None, None], False),
])
def test_saved_retry_demo_offline(script, statuses, delivered, monkeypatch):
    demo = load_practice('29', 'notifications_demo')
    monkeypatch.setattr(demo, 'ATTEMPT_DEADLINE_SECONDS', 0.025)
    real_sleep = asyncio.sleep
    delays, requests = [], []
    async def fake_backoff(delay):
        delays.append(delay)
    monkeypatch.setattr(demo.asyncio, 'sleep', fake_backoff)
    async def provider(request):
        reply = script[len(requests)]
        requests.append(request)
        if reply == 'deadline':
            await real_sleep(1)
        if reply == 'read-timeout':
            raise httpx.ReadTimeout('Synthetic provider delay', request=request)
        return httpx.Response(reply, headers={'Retry-After': '99', 'X-Request-ID': 'fake-id'})
    async def run():
        async with httpx.AsyncClient(base_url='https://notify.invalid',
                                     transport=httpx.MockTransport(provider), trust_env=False) as client:
            return await demo.deliver_notification(client, notification_id='event-101',
                                                   ticket_id=101, payload={'ticket_id':101})
    outcome = asyncio.run(run())
    assert outcome.delivered == delivered
    assert outcome.attempts == len(requests) == len(script)
    assert [f.status_code for f in outcome.failures] == statuses
    assert len(delays) == len(script)-1 and all(d <= demo.MAX_RETRY_DELAY_SECONDS for d in delays)
    assert all(r.headers['Idempotency-Key'] == 'event-101' for r in requests)
    if 'deadline' in script:
        assert all(f.error_type == 'AttemptDeadlineExceeded' for f in outcome.failures)
    if 'read-timeout' in script:
        assert outcome.failures[1].error_type == 'ReadTimeout'
        assert outcome.failures[0].provider_request_id == 'fake-id'
    if script == [401]:
        assert not outcome.failures[0].retryable


def test_lesson31_exact_effect_checkpoints():
    assert review_trace() == [
        ('interrupted claim', 'pending', 0), ('unprotected first effect', 'pending', 1),
        ('unprotected replay', 'pending', 2), ('protected first effect', 'pending', 1),
        ('protected replay', 'pending', 1), ('acknowledged', 'delivered', 1),
        ('extra replay', 'delivered', 1),
    ]
