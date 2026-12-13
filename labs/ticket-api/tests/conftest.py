import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import jwt
import pytest
from alembic import command
from alembic.config import Config
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from sqlalchemy import event, text
from sqlalchemy.orm import Session
from app.auth import Verifier
from app.db import make_engine
from app.main import create_app
from app.models import Account

@pytest.fixture
def env():
    url = os.environ.get('LAB_TEST_DATABASE_URL')
    if not url:
        pytest.skip('Set LAB_TEST_DATABASE_URL to a disposable PostgreSQL database')
    schema = 'lab_' + uuid4().hex
    admin = make_engine(url)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    engine = make_engine(url)
    @event.listens_for(engine, 'connect')
    def search_path(connection, record):
        previous = connection.autocommit
        connection.autocommit = True
        with connection.cursor() as cursor:
            cursor.execute(f'SET search_path TO "{schema}"')
        connection.autocommit = previous
    try:
        config = Config('alembic.ini')
        with engine.begin() as connection:
            config.attributes['connection'] = connection
            command.upgrade(config, 'head')
        key = rsa.generate_private_key(public_exponent=65537,key_size=2048)
        verify = Verifier(key.public_key())
        with Session(engine) as db, db.begin():
            for subject, role in [('alice','requester'),('bob','requester'),('agent','agent'),('agent2','agent'),('admin','administrator')]:
                db.add(Account(subject=subject,role=role))
        app = create_app(engine,verify)
        def token(subject='alice', **overrides):
            now = datetime.now(timezone.utc)
            claims = dict(sub=subject,iss=verify.issuer,aud=verify.audience,iat=now,exp=now+timedelta(minutes=5))
            return jwt.encode(claims | overrides,key,algorithm='RS256')
        def headers(subject='alice',key='request-1'):
            return {'Authorization':f'Bearer {token(subject)}','Idempotency-Key':key}
        with TestClient(app) as client:
            yield client,engine,headers,token,app
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin.dispose()
