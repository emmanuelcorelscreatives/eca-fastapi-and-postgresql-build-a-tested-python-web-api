"""Static contract reconciliation for L32–37, explicitly NOT PostgreSQL tests."""
import ast
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


def source(name):
    return (LAB/name).read_text()


def test_application_seams_reconciled_without_constructing_db():
    tree = ast.parse(source('app/main.py'))
    factory, = [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name == 'create_app']
    assert [a.arg for a in factory.args.args] == ['engine','verifier']
    assert 'app.state.get_db = get_db' in source('app/main.py')
    assert 'get_notification_publisher' not in source('app/main.py')
    assert 'TicketEvent' not in source('app/models.py')
    assert 'class Account' in source('app/models.py')
    assert '/resolve' not in source('app/main.py')


def test_migration_declares_required_requester_not_a_live_schema_check():
    tree = ast.parse(source('alembic/versions/0001_initial.py'))
    tickets, = [n for n in ast.walk(tree) if isinstance(n,ast.Call)
        and isinstance(n.func,ast.Attribute) and n.func.attr == 'create_table'
        and n.args and isinstance(n.args[0],ast.Constant) and n.args[0].value == 'tickets']
    requester, = [n for n in tickets.args[1:] if isinstance(n,ast.Call)
        and n.args and isinstance(n.args[0],ast.Constant) and n.args[0].value == 'requester_id']
    nullable, = [k.value for k in requester.keywords if k.arg == 'nullable']
    assert isinstance(nullable,ast.Constant) and nullable.value is False


def test_current_database_fixture_is_schema_isolated_not_savepoint_recipe():
    text = source('tests/conftest.py')
    assert "os.environ.get('LAB_TEST_DATABASE_URL')" in text
    assert "schema = 'lab_' + uuid4().hex" in text
    assert "command.upgrade(config, 'head')" in text
    assert 'DROP SCHEMA' in text
    assert 'create_savepoint' not in text
