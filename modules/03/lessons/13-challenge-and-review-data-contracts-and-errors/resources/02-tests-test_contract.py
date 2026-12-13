FastAPI and PostgreSQL: Build a Tested Python Web API — Lesson 13: Challenge and review: Data contracts and errors
Resource: tests/test_contract.py
Purpose: Executable response-body and generated-documentation checks for create, list, and detail operations.

import pytest
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)
INPUT = {"title": "Printer offline", "description": "Third floor"}
PUBLIC = {"id": 7, **INPUT}


@pytest.mark.parametrize(
    "method,path,expected_status,expected_body",
    [
        ("POST", "/tickets", 201, PUBLIC),
        ("GET", "/tickets", 200, [PUBLIC]),
        ("GET", "/tickets/7", 200, PUBLIC),
    ],
)
def test_public_response(method, path, expected_status, expected_body):
    request_options = {"json": INPUT} if method == "POST" else {}
    response = client.request(method, path, **request_options)
    assert response.status_code == expected_status
    assert response.json() == expected_body


@pytest.mark.parametrize(
    "path,method,status,is_list",
    [
        ("/tickets", "post", "201", False),
        ("/tickets", "get", "200", True),
        ("/tickets/{ticket_id}", "get", "200", False),
    ],
)
def test_documented_output(path, method, status, is_list):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    document = response.json()
    documented_schema = document["paths"][path][method]["responses"][status]["content"]["application/json"]["schema"]
    if is_list:
        assert documented_schema["type"] == "array"
        documented_schema = documented_schema["items"]
    assert documented_schema["$ref"] == "#/components/schemas/TicketPublic"
    properties = document["components"]["schemas"]["TicketPublic"]["properties"]
    assert set(properties) == set(PUBLIC)


Verified course plan date: 2026-11-03