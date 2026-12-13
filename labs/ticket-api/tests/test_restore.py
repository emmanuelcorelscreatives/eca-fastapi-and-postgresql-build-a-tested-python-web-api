"""Optional local PostgreSQL logical backup/restore rehearsal; never overwrites source."""
import os
from pathlib import Path
import shutil
import subprocess
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url
from app.db import make_engine
from app.worker import deliver_once


def test_restore_to_fresh_database(env, tmp_path):
    if os.environ.get('LAB_TEST_RESTORE') != '1':
        pytest.skip('Opt in with LAB_TEST_RESTORE=1 using a disposable server and CREATEDB role')
    tools = [shutil.which(name) for name in ('pg_dump', 'pg_restore')]
    assert all(tools), 'Install matching PostgreSQL client tools first'
    client, engine, headers, _, _ = env
    created = client.post('/tickets', headers=headers(), json={'title':'Restoration check','description':'Synthetic'})
    assert created.status_code == 201
    ticket_id = created.json()['id']
    assert deliver_once(engine)
    with engine.connect() as connection:
        schema = connection.scalar(text('SELECT current_schema()'))
    source = make_url(os.environ['LAB_TEST_DATABASE_URL'])
    name = 'lab_restore_' + uuid4().hex
    target = source.set(database=name)
    admin = make_engine(source.render_as_string(hide_password=False))
    dump = tmp_path / 'lab.dump'
    ids_sql = text('SELECT t.id, e.id AS event_id, n.event_id AS inbox_event_id '
                   'FROM tickets t JOIN outbox_events e ON t.id=e.ticket_id '
                   'JOIN inbox_notifications n ON e.id=n.event_id')

    def client_run(tool, url, *args):
        # Pass the local password via the process environment, not command arguments.
        opts = {k: os.environ[k] for k in ('PATH', 'LANG') if k in os.environ}
        if url.password is not None:
            opts['PGPASSWORD'] = url.password
        dsn = url._replace(drivername='postgresql', password=None).render_as_string(hide_password=False)
        subprocess.run([tool, '--no-password', '--dbname', dsn, *map(str,args)], env=opts,
                       check=True, capture_output=True, timeout=25)

    with admin.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
        connection.execute(text(f'CREATE DATABASE "{name}" TEMPLATE template0'))
    try:
        client_run(tools[0],source,'--format=custom','--schema',schema,'--file',dump)
        assert Path(dump).stat().st_size > 0
        client_run(tools[1],target,'--exit-on-error','--no-owner','--no-acl',dump)
        restored = make_engine(target.render_as_string(hide_password=False))
        try:
            with engine.connect() as original, restored.begin() as replay:
                replay.execute(text(f'SET LOCAL search_path TO "{schema}"'))
                for connection in (original,replay):
                    assert connection.scalar(text('SELECT version_num FROM alembic_version')) == '0001'
                    for table in ('tickets','idempotency_records','outbox_events','inbox_notifications'):
                        assert connection.scalar(text(f'SELECT count(*) FROM {table}')) == 1
                old_row, new_row = original.execute(ids_sql).one(), replay.execute(ids_sql).one()
                assert old_row == new_row
                assert new_row.id == ticket_id and new_row.event_id == new_row.inbox_event_id
                assert replay.scalar(text('SELECT title FROM tickets WHERE id=:id'), {'id': ticket_id}) == 'Restoration check'
        finally:
            restored.dispose()
    finally:
        with admin.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
            connection.execute(text(f'DROP DATABASE "{name}"'))
        admin.dispose()
        dump.unlink(missing_ok=True)
