import pytest
from app.core.middleware import api_security_middleware
from fastapi import FastAPI
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "Test\x00User"),
        ("name", "Test\nUser"),
        ("email", "test\x00@example.com"),
        ("subject", "Test\x1bSubject"),
        ("subject", "Test\nSubject"),
        ("message", "Valid message\x00with invalid character"),
        ("message", "Valid message\x1bwith invalid character"),
    ],
)
def test_control_characters_rejected(client, valid_contact, field, value):
    payload = {**valid_contact, field: value}
    response = client.post("/api/contact", json=payload)

    assert response.status_code == 422
    assert response.headers["Cache-Control"] == "no-store"


def test_multilingual_multiline_message(client, valid_contact):
    payload = {
        **valid_contact,
        "name": "ტესტი",
        "message": "გამარჯობა!\nThis is a multiline message.\tThank you.",
    }

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 200


def test_unexpected_exception_is_sanitized():
    app = FastAPI()
    app.middleware("http")(api_security_middleware)

    @app.get("/api/test-error")
    async def test_error():
        raise RuntimeError("PRIVATE_EXCEPTION_MARKER")

    with TestClient(app) as client:
        response = client.get("/api/test-error")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error."}
    assert response.headers["Cache-Control"] == "no-store"
    assert "PRIVATE_EXCEPTION_MARKER" not in response.text
