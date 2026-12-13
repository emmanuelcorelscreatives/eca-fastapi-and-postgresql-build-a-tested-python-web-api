"""Only the actual standalone L35 handout example; not the integrated API."""
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
import logging
from pathlib import Path
import sys

from fastapi.testclient import TestClient
import pytest


@pytest.fixture
def demo():
    # The original handout intentionally configures a global logger on import.
    # Keep and restore that exact state to avoid altering the integrated API logger.
    logger = logging.getLogger('ticket_api')
    saved = (logger.level, logger.propagate, logger.handlers[:], logger.disabled)
    stream = io.StringIO()
    logger.handlers = []
    try:
        spec = spec_from_file_location('lesson35_exact', Path(__file__).with_name('logging_demo.py'))
        module = module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        module.handler.setStream(stream)
        yield module, stream
    finally:
        for handler in logger.handlers:
            if handler not in saved[2]:
                handler.close()
        logger.setLevel(saved[0])
        logger.propagate, logger.handlers, logger.disabled = saved[1:]
        sys.modules.pop('lesson35_exact', None)


def records(stream):
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def test_valid_lookup_has_template_route_and_response_id(demo):
    module, stream = demo
    with TestClient(module.app) as client:
        response = client.get('/tickets/42')
    assert response.status_code == 200
    assert response.json() == {'id':42, 'status':'open'}
    assert records(stream) == [{'level':'INFO', 'event':'request_complete',
        'request_id':response.headers['x-request-id'], 'method':'GET',
        'route':'/tickets/{ticket_id}', 'status_code':200}]
    assert module.request_id_var.get() == '-'


def test_operational_error_and_request_share_id_without_sentinel(demo):
    module, stream = demo
    with TestClient(module.app) as client:
        response = client.get('/tickets/42?simulate_failure=true',
                              headers={'Authorization':'Bearer TRAINING_SECRET_42'})
    assert response.status_code == 503
    assert response.json() == {'detail':'Ticket storage unavailable'}
    rows = records(stream)
    assert [r['event'] for r in rows] == ['ticket_lookup_failed', 'request_complete']
    assert {r['request_id'] for r in rows} == {response.headers['x-request-id']}
    assert rows[0]['error_kind'] == 'OSError' and rows[0]['component'] == 'ticket_store'
    assert rows[1]['status_code'] == 503
    assert 'TRAINING_SECRET_42' not in stream.getvalue() + response.text
    assert 'simulate_failure' not in stream.getvalue()
    assert 'simulated storage failure' not in response.text


def test_request_ids_do_not_leak_between_sequential_requests(demo):
    module, stream = demo
    with TestClient(module.app) as client:
        first = client.get('/tickets/42?simulate_failure=true')
        second = client.get('/tickets/43')
    rows = records(stream)
    assert first.headers['x-request-id'] != second.headers['x-request-id']
    assert rows[0]['request_id'] == rows[1]['request_id'] == first.headers['x-request-id']
    assert rows[2]['request_id'] == second.headers['x-request-id']
    module.logger.info('outside_request')
    assert records(stream)[-1]['request_id'] == '-'


def test_unmatched_route_is_identified_without_raw_url(demo):
    module, stream = demo
    with TestClient(module.app) as client:
        response = client.get('/missing?fake_secret=TRAINING_SECRET_42')
    assert response.status_code == 404
    row, = records(stream)
    assert row['route'] == 'unmatched' and row['status_code'] == 404
    assert '/missing' not in stream.getvalue() and 'TRAINING_SECRET_42' not in stream.getvalue()


def test_formatter_and_context_reset_when_call_next_raises(demo):
    module, stream = demo
    import asyncio
    from starlette.requests import Request
    async def fail(request):
        raise RuntimeError('synthetic route failure')
    request = Request({'type':'http', 'method':'GET', 'path':'/tickets/42', 'headers':[]})
    with pytest.raises(RuntimeError, match='synthetic route failure'):
        asyncio.run(module.correlate(request, fail))
    assert module.request_id_var.get() == '-'
    # A raised, unhandled exception is NOT a correlated error contract in this example.
    assert records(stream) == []
