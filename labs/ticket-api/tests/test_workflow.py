from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import logging
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from app.models import Account, Comment, IdempotencyRecord, InboxNotification, OutboxEvent, Ticket
from app.worker import deliver_once

BODY = {'title':'Printer offline','description':'Synthetic queue issue'}
def create(client,headers,**changes):
    return client.post('/tickets',headers=headers,json=BODY | changes)
def count(engine,model):
    with Session(engine) as db:
        return db.scalar(select(func.count()).select_from(model))

def test_contract_and_openapi(env):
    c,e,h,t,a = env
    assert c.get('/health').json() == {'status':'ok'}
    assert c.get('/ready').status_code == 200
    r = create(c,h())
    assert r.status_code == 201
    assert set(r.json()) == {'title','description','id','requester_id','agent_id','status'}
    for changes in [{'title':'   '},{'title':'x'*201},{'requester_id':999}]:
        assert create(c,h(key='bad'),**changes).status_code == 422
    for query in ['limit=101','offset=-1']:
        assert c.get('/tickets?'+query,headers=h()).status_code == 422
    assert c.get('/tickets/999999',headers=h()).status_code == 404
    api = c.get('/openapi.json').json()
    assert '201' in api['paths']['/tickets']['post']['responses']
    assert api['paths']['/tickets']['post']['security'] == [{'HTTPBearer':[]}]
    assert count(e,Ticket) == 1

@pytest.mark.parametrize('bad',['missing','expired','audience','issuer','subject','tampered','unknown'])
def test_authentication(env,bad):
    c,e,h,t,a = env
    opts = {'expired':{'exp':datetime.now(timezone.utc)-timedelta(minutes=1)},'audience':{'aud':'wrong'},'issuer':{'iss':'wrong'},'subject':{'sub':''},'unknown':{'sub':'unknown'}}
    value = t(**opts.get(bad,{}))
    if bad == 'tampered':
        x,y,z = value.split('.')
        value = '.'.join([x,y,('A' if z[0] != 'A' else 'B')+z[1:]])
    r = c.get('/tickets',headers={} if bad == 'missing' else {'Authorization':f'Bearer {value}'})
    assert r.status_code == (403 if bad == 'unknown' else 401)
    if r.status_code == 401:
        assert r.headers['www-authenticate'] == 'Bearer'

def test_permissions_and_comments(env):
    c,e,h,t,a = env
    path = '/tickets/'+str(create(c,h()).json()['id'])
    assert c.get(path,headers=h('bob')).status_code == 404
    assert c.get('/tickets',headers=h('bob')).json() == []
    assert c.get(path,headers=h('agent')).status_code == 404
    assert c.patch(path+'/status',headers=h(),json={'status':'resolved'}).status_code == 403
    with Session(e) as db:
        agent = db.scalar(select(Account.id).where(Account.subject == 'agent'))
        bob = db.scalar(select(Account.id).where(Account.subject == 'bob'))
    assert c.patch(path+'/assignee',headers=h(),json={'agent_id':agent}).status_code == 403
    assert c.patch(path+'/assignee',headers=h('admin'),json={'agent_id':bob}).status_code == 422
    assert c.patch(path+'/assignee',headers=h('admin'),json={'agent_id':agent}).status_code == 200
    assert c.get(path,headers=h('agent')).status_code == 200
    assert c.get(path,headers=h('agent2')).status_code == 404
    assert c.patch(path+'/status',headers=h('agent'),json={'status':'resolved'}).status_code == 200
    assert c.patch(path+'/status',headers=h('agent'),json={'status':'invented'}).status_code == 422
    assert c.post(path+'/comments',headers=h('bob'),json={'body':'no'}).status_code == 404
    assert c.post(path+'/comments',headers=h('agent'),json={'body':'Checked'}).status_code == 201
    assert len(c.get(path+'/comments',headers=h()).json()) == 1
    assert count(e,Comment) == 1

def test_disabled_account(env):
    c,e,h,t,a = env
    with Session(e) as db, db.begin():
        db.scalar(select(Account).where(Account.subject == 'alice')).is_active = False
    assert c.get('/tickets',headers=h()).status_code == 403

def test_idempotency_scope_conflict_and_replay(env):
    c,e,h,t,a = env
    first, replay = create(c,h()),create(c,h())
    assert (first.status_code,replay.status_code) == (201,200)
    assert first.json() == replay.json()
    assert create(c,h(),title='Changed').status_code == 409
    assert create(c,h('bob')).status_code == 201
    assert create(c,h(key=' ')).status_code == 400
    assert count(e,Ticket) == count(e,OutboxEvent) == count(e,IdempotencyRecord) == 2

def test_concurrent_same_key(env):
    c,e,h,t,a = env
    headers = h()
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _:create(c,headers),range(2)))
    assert sorted(r.status_code for r in responses) == [200,201]
    assert len({r.json()['id'] for r in responses}) == 1
    assert count(e,Ticket) == count(e,OutboxEvent) == 1

def test_worker_interruption_replay_and_skip_locked(env):
    c,e,h,t,a = env
    create(c,h())
    with pytest.raises(RuntimeError,match='Simulated interruption'):
        deliver_once(e,fail_before_commit=True)
    assert count(e,InboxNotification) == 0
    with Session(e) as db, db.begin():
        event = db.scalar(select(OutboxEvent).with_for_update())
        assert event.delivered_at is None
        assert deliver_once(e) is False
    assert deliver_once(e) is True
    assert deliver_once(e) is False
    with Session(e) as db, db.begin():
        event = db.scalar(select(OutboxEvent))
        assert event.delivered_at is not None
        event.delivered_at = None
    assert deliver_once(e) is True
    assert count(e,InboxNotification) == 1

def test_route_failure_rolls_back_whole_unit_of_work(env):
    c,e,h,t,a = env
    with e.begin() as connection:
        connection.execute(text('ALTER TABLE outbox_events ADD CONSTRAINT forced_failure CHECK (ticket_id < 0)'))
    with TestClient(a,raise_server_exceptions=False) as failing:
        assert create(failing,h()).status_code == 500
    assert count(e,Ticket) == count(e,OutboxEvent) == count(e,IdempotencyRecord) == 0
    with e.begin() as connection:
        connection.execute(text('ALTER TABLE outbox_events DROP CONSTRAINT forced_failure'))
    assert create(c,h()).status_code == 201

def test_logging_excludes_credentials_and_payload(env,caplog):
    c,e,h,t,a = env
    headers = h()
    with caplog.at_level(logging.INFO,logger='ticket_api'):
        r = create(c,headers)
    messages = [record.message for record in caplog.records if record.name == 'ticket_api']
    record = json.loads(messages[-1])
    assert record['request_id'] == r.headers['x-request-id']
    assert record['status'] == 201
    assert headers['Authorization'] not in '\n'.join(messages)
    assert BODY['description'] not in '\n'.join(messages)


def test_dependency_override_is_scoped(env):
    c,e,h,t,a = env
    used = []
    def replacement():
        with Session(e, expire_on_commit=False) as db, db.begin():
            used.append(True)
            yield db
    a.dependency_overrides[a.state.get_db] = replacement
    try:
        assert create(c,h()).status_code == 201
        assert used == [True]  # account and handler share one transaction
    finally:
        a.dependency_overrides.clear()
    assert len(c.get('/tickets',headers=h()).json()) == 1
    assert used == [True]


def test_commit_failure_cannot_send_success(env):
    c,e,h,t,a = env
    # Flush succeeds, but PostgreSQL rejects the deferred FK at commit.
    with e.begin() as conn:
        conn.execute(text('ALTER TABLE outbox_events ADD COLUMN forced_fk INTEGER DEFAULT -1'))
        conn.execute(text('ALTER TABLE outbox_events ADD CONSTRAINT forced_fk '
                          'FOREIGN KEY (forced_fk) REFERENCES tickets(id) DEFERRABLE INITIALLY DEFERRED'))
    with TestClient(a,raise_server_exceptions=False) as failing:
        assert create(failing,h()).status_code == 500
    assert count(e,Ticket) == count(e,OutboxEvent) == count(e,IdempotencyRecord) == 0
