"""Actual lab API and unit of work; disposable SQLite + injected errors, NOT PG."""
import json
import logging
from uuid import UUID

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.main import create_app
from app.models import Account, Comment, Ticket


class FixtureVerifier:
    def verify(self, token):
        return {'SYNTHETIC_ALICE_TOKEN': 'alice', 'SYNTHETIC_BOB_TOKEN': 'bob'}[token]


@pytest.fixture
def offline():
    # One ephemeral connection shared across sequential ASGI/test threads only.
    engine = create_engine('sqlite://', poolclass=StaticPool,
                           connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        owner = Account(subject='alice', role='requester')
        db.add_all([owner, Account(subject='bob', role='requester')])
        db.flush()
        ticket = Ticket(requester_id=owner.id, title='Synthetic ticket', description='Fixture only')
        db.add(ticket)
        db.flush()
        ticket_id = ticket.id
    yield create_app(engine, FixtureVerifier()), engine, ticket_id
    engine.dispose()


def auth(who='ALICE'):
    return {'Authorization':f'Bearer SYNTHETIC_{who}_TOKEN'}


def count_comments(engine):
    with Session(engine) as db:
        return db.scalar(select(func.count()).select_from(Comment))


@pytest.mark.parametrize('hook', ['after_flush', 'before_commit'])
def test_failed_write_gets_generic_500_matching_error_and_completion_id(offline, caplog, hook):
    app, engine, ticket_id = offline
    body_marker = 'SYNTHETIC_PRIVATE_BODY'
    query_marker = 'SYNTHETIC_PRIVATE_QUERY'
    error_marker = 'SYNTHETIC_RAW_DRIVER_ERROR'
    client_id = 'SYNTHETIC_INCOMING_ID'
    calls = []

    def interrupt(session, *args):
        assert session.bind is engine
        # The comment route flushes before dependency teardown. Verify SQLite
        # can see the pending write in this transaction before forcing failure.
        calls.append(session.scalar(select(func.count()).select_from(Comment)))
        raise SQLAlchemyError(error_marker)

    with TestClient(app) as client, caplog.at_level(logging.INFO, logger='ticket_api'):
        event.listen(Session, hook, interrupt)
        try:
            response = client.post(f'/tickets/{ticket_id}/comments?trace={query_marker}',
                                   headers=auth() | {'X-Request-ID':client_id}, json={'body':body_marker})
        finally:
            event.remove(Session, hook, interrupt)
        assert calls == [1]
        assert (response.status_code, response.json()) == (500, {'detail':'Internal Server Error'})
        assert count_comments(engine) == 0
        request_id = response.headers['x-request-id']
        assert str(UUID(request_id)) == request_id and request_id != client_id
        logs = [r for r in caplog.records if r.name == 'ticket_api']
        error, completion = logs
        assert [error.levelname,completion.levelname] == ['ERROR','INFO']
        assert json.loads(error.message) == {'event':'database_unit_of_work_failed',
                                               'request_id':request_id,'status':500}
        assert (error.event,error.request_id,error.status) == ('database_unit_of_work_failed',request_id,500)
        fields = json.loads(completion.message)
        assert (fields['request_id'],fields['status'],fields['method']) == (request_id,500,'POST')
        assert set(fields) == {'request_id','status','method','duration_ms'}
        assert all(r.exc_info is None and r.stack_info is None for r in logs)
        for marker in (body_marker,query_marker,error_marker,client_id,auth()['Authorization']):
            assert marker not in caplog.text + response.text + str(dict(response.headers))
        retry = client.post(f'/tickets/{ticket_id}/comments', headers=auth(), json={'body':'Synthetic retry'})
        assert retry.status_code == 201 and count_comments(engine) == 1
        assert retry.headers['x-request-id'] != request_id


@pytest.mark.parametrize('case,expected', [('anonymous',401),('not_owner',404),('invalid',422),('valid',201)])
def test_ordinary_http_status_and_headers_are_not_rewritten(offline, caplog, case, expected):
    app, engine, ticket_id = offline
    headers = {} if case == 'anonymous' else auth('BOB' if case == 'not_owner' else 'ALICE')
    body = {} if case == 'invalid' else {'body':'Synthetic comment'}
    with caplog.at_level(logging.INFO, logger='ticket_api'), TestClient(app) as client:
        response = client.post(f'/tickets/{ticket_id}/comments', headers=headers, json=body)
        assert response.status_code == expected
        assert response.headers['x-request-id']
        if expected == 401:
            assert response.headers['www-authenticate'] == 'Bearer'
        if expected == 404:
            assert response.json() == {'detail':'Ticket not found'}
        if expected == 422:
            assert response.json()['detail'][0]['loc'] == ['body','body']
        assert count_comments(engine) == (1 if expected == 201 else 0)
    rows = [r for r in caplog.records if r.name == 'ticket_api']
    assert len(rows) == 1 and rows[0].levelname == 'INFO'
    assert json.loads(rows[0].message)['status'] == expected
