import hashlib
import json
import logging
import time
from contextlib import asynccontextmanager
from uuid import uuid4
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.responses import JSONResponse
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import sessionmaker
from .auth import identity_dependency
from .models import Account, Comment, IdempotencyRecord, OutboxEvent, Ticket
from .schemas import Assignment, CommentCreate, CommentPublic, StatusUpdate, TicketCreate, TicketPublic

log = logging.getLogger('ticket_api')


class DatabaseUnitOfWorkFailure(Exception):
    """Internal signal only; never carries SQL, parameters or exception text."""


def create_app(engine, verifier):
    sessions = sessionmaker(engine, expire_on_commit=False)

    @asynccontextmanager
    async def lifespan(app):
        yield
        engine.dispose()

    app = FastAPI(title='Local training ticket API', lifespan=lifespan)

    def get_db():
        # One unit of work includes account lookup AND route writes. No nested begin().
        try:
            with sessions() as db, db.begin():
                yield db
        except SQLAlchemyError:
            # The transaction/session contexts unwind before the signal is handled.
            # Do not swallow HTTPException or unrelated application errors.
            raise DatabaseUnitOfWorkFailure() from None

    app.state.get_db = get_db
    verified_subject = identity_dependency(verifier)

    def actor(subject=Depends(verified_subject), db=Depends(get_db, scope="function")):
        account = db.scalar(select(Account).where(Account.subject == subject))
        if account is None or not account.is_active:
            raise HTTPException(403, 'Account unavailable')
        return account

    def role(account, *roles):
        if account.role not in roles:
            raise HTTPException(403, 'Operation forbidden')

    def visible(ticket_id, account, db):
        ticket = db.get(Ticket, ticket_id)
        if ticket is None or not (account.role == 'administrator' or
            account.role == 'requester' and ticket.requester_id == account.id or
            account.role == 'agent' and ticket.agent_id == account.id):
            raise HTTPException(404, 'Ticket not found')
        return ticket

    @app.middleware('http')
    async def diagnostics(request, call_next):
        request_id = str(uuid4())
        start = time.monotonic()
        try:
            response = await call_next(request)
        except DatabaseUnitOfWorkFailure:
            # Fixed allowlisted metadata only: no traceback, exception value,
            # URL, body, query, headers, SQL or driver parameters.
            log.error(json.dumps({'event':'database_unit_of_work_failed',
                                  'request_id':request_id, 'status':500}),
                      extra={'event':'database_unit_of_work_failed',
                             'request_id':request_id, 'status':500})
            response = JSONResponse(status_code=500,
                                    content={'detail':'Internal Server Error'})
        response.headers['X-Request-ID'] = request_id
        # Never log headers, credentials, query strings or request bodies.
        log.info(json.dumps({'request_id':request_id, 'method':request.method,
                            'status':response.status_code,
                            'duration_ms':round((time.monotonic()-start)*1000, 2)}))
        return response

    @app.get('/health')
    def health():
        return {'status':'ok'}

    @app.get('/ready')
    def ready():
        try:
            with engine.connect() as connection:
                connection.execute(text('SELECT 1'))
        except SQLAlchemyError:
            raise HTTPException(503, 'Database unavailable') from None
        return {'status':'ready'}

    @app.post('/tickets', response_model=TicketPublic, status_code=201,
              responses={200: {"model": TicketPublic, "description": "Idempotent replay"},
                         409: {"description": "Key already used with different input"}})
    def create_ticket(payload: TicketCreate, response: Response,
                      key: str = Header(alias='Idempotency-Key', min_length=1, max_length=128),
                      account=Depends(actor), db=Depends(get_db, scope="function")):
        role(account, 'requester')
        if not key.strip():
            raise HTTPException(400, 'Blank idempotency key')
        digest = hashlib.sha256(json.dumps(payload.model_dump(), sort_keys=True,
                                          separators=(',',':')).encode()).hexdigest()
        reserved = db.scalar(insert(IdempotencyRecord).values(
            requester_id=account.id, key=key, request_hash=digest
        ).on_conflict_do_nothing(index_elements=['requester_id','key']).returning(IdempotencyRecord.id))
        if reserved is None:
            record = db.scalar(select(IdempotencyRecord).where(
                IdempotencyRecord.requester_id == account.id, IdempotencyRecord.key == key))
            if record.request_hash != digest:
                raise HTTPException(409, 'Idempotency key used for different input')
            response.status_code = 200
            return TicketPublic.model_validate(db.get(Ticket, record.ticket_id))
        ticket = Ticket(**payload.model_dump(), requester_id=account.id)
        db.add(ticket)
        db.flush()
        db.get(IdempotencyRecord, reserved).ticket_id = ticket.id
        db.add(OutboxEvent(id=str(uuid4()), ticket_id=ticket.id, requester_id=account.id))
        db.flush()
        return TicketPublic.model_validate(ticket)

    @app.get('/tickets', response_model=list[TicketPublic])
    def list_tickets(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100),
                     account=Depends(actor), db=Depends(get_db, scope="function")):
        statement = select(Ticket)
        if account.role == 'requester':
            statement = statement.where(Ticket.requester_id == account.id)
        elif account.role == 'agent':
            statement = statement.where(Ticket.agent_id == account.id)
        return db.scalars(statement.order_by(Ticket.id).offset(offset).limit(limit)).all()

    @app.get('/tickets/{ticket_id}', response_model=TicketPublic)
    def read_ticket(ticket_id: int, account=Depends(actor), db=Depends(get_db, scope="function")):
        return visible(ticket_id, account, db)

    @app.patch('/tickets/{ticket_id}/status', response_model=TicketPublic)
    def change_status(ticket_id: int, payload: StatusUpdate, account=Depends(actor), db=Depends(get_db, scope="function")):
        role(account, 'agent','administrator')
        ticket = visible(ticket_id, account, db)
        ticket.status = payload.status
        db.flush()
        return TicketPublic.model_validate(ticket)

    @app.patch('/tickets/{ticket_id}/assignee', response_model=TicketPublic)
    def assign(ticket_id: int, payload: Assignment, account=Depends(actor), db=Depends(get_db, scope="function")):
        role(account, 'administrator')
        ticket = visible(ticket_id, account, db)
        agent = db.get(Account, payload.agent_id)
        if agent is None or not agent.is_active or agent.role != 'agent':
            raise HTTPException(422, 'Select an active agent')
        ticket.agent_id = agent.id
        db.flush()
        return TicketPublic.model_validate(ticket)

    @app.get('/tickets/{ticket_id}/comments', response_model=list[CommentPublic])
    def comments(ticket_id: int, account=Depends(actor), db=Depends(get_db, scope="function")):
        visible(ticket_id, account, db)
        return db.scalars(select(Comment).where(Comment.ticket_id == ticket_id).order_by(Comment.id)).all()

    @app.post('/tickets/{ticket_id}/comments', response_model=CommentPublic, status_code=201)
    def comment(ticket_id: int, payload: CommentCreate, account=Depends(actor), db=Depends(get_db, scope="function")):
        visible(ticket_id, account, db)
        item = Comment(ticket_id=ticket_id, author_id=account.id, body=payload.body)
        db.add(item)
        db.flush()
        return CommentPublic.model_validate(item)

    return app
