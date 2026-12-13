"""Exact saved L39 probe; no Docker, network connection or DB construction."""
from pathlib import Path
import runpy
from urllib.parse import urlsplit, unquote

import pytest

PROBE = Path(__file__).with_name('config_probe.py')


@pytest.fixture
def config(monkeypatch, tmp_path):
    secret = tmp_path / 'synthetic-secret'
    secret.write_text('training-only', encoding='utf-8')
    for name, value in {'APP_ENV':'local', 'DATABASE_HOST':'db', 'DATABASE_USER':'ticket_app',
                        'DATABASE_NAME':'tickets', 'DATABASE_PASSWORD_FILE':str(secret)}.items():
        monkeypatch.setenv(name, value)
    return secret


def test_exact_probe_constructs_but_does_not_print_secret(config, capsys):
    values = runpy.run_path(str(PROBE))
    assert values['database_url'] == 'postgresql+psycopg://ticket_app:training-only@db:5432/tickets'
    assert capsys.readouterr().out == ('environment=local; host=db; secret_read=yes; '
                                      'database_url=constructed (not printed)\n')


def test_special_characters_are_encoded_without_losing_the_input(config, monkeypatch, capsys):
    secret = 'FAKE:@/%?# café'
    config.write_text(secret, encoding='utf-8')
    monkeypatch.setenv('DATABASE_USER', 'user@demo')
    monkeypatch.setenv('DATABASE_NAME', 'tickets/demo')
    values = runpy.run_path(str(PROBE))
    parsed = urlsplit(values['database_url'])
    assert unquote(parsed.password) == secret
    assert unquote(parsed.username) == 'user@demo'
    assert unquote(parsed.path[1:]) == 'tickets/demo'
    assert secret not in capsys.readouterr().out


def test_empty_password_rejected_before_report(config, capsys):
    config.write_text('')
    with pytest.raises(ValueError, match='missing database password'):
        runpy.run_path(str(PROBE))
    assert capsys.readouterr().out == ''


def test_missing_password_file_is_a_file_error_not_database_failure(config, capsys):
    config.unlink()
    with pytest.raises(FileNotFoundError):
        runpy.run_path(str(PROBE))
    assert capsys.readouterr().out == ''


def test_unset_app_environment_is_not_loaded_from_env_file(config, monkeypatch, capsys):
    monkeypatch.delenv('APP_ENV')
    with pytest.raises(KeyError, match='APP_ENV'):
        runpy.run_path(str(PROBE))
    assert capsys.readouterr().out == ''


def test_trailing_newline_is_not_silently_removed(config, capsys):
    config.write_text('training-only\n')
    values = runpy.run_path(str(PROBE))
    assert values['database_url'].endswith('@db:5432/tickets')
    assert unquote(urlsplit(values['database_url']).password) == 'training-only\n'
    assert '%0A' in values['database_url']
    assert 'training-only' not in capsys.readouterr().out
