import pytest


@pytest.mark.parametrize(
    "endpoint",
    [
        "/docs",
        "/redoc",
        "/openapi.json",
        "/api/nonexistent",
    ],
)
def test_unavailable_endpoints(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 404


def test_unsupported_content_type(client):
    response = client.post(
        "/api/contact",
        content="PRIVATE_TEST_MARKER",
        headers={"Content-Type": "text/plain"},
    )

    assert response.status_code == 415
    assert "PRIVATE_TEST_MARKER" not in response.text
    assert response.headers["cache-control"] == "no-store"


def test_missing_content_type(client):
    response = client.post(
        "/api/contact",
        content=b"test",
    )

    assert response.status_code == 415


def test_malformed_json(client):
    response = client.post(
        "/api/contact",
        content='{"name":',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


def test_validation_privacy(client, valid_contact):
    marker = "PRIVATE_VALIDATION_MARKER"

    valid_contact["email"] = marker

    response = client.post(
        "/api/contact",
        json=valid_contact,
    )

    assert response.status_code == 422
    assert marker not in response.text
    assert response.headers["cache-control"] == "no-store"


def test_contact_cache_control(client, valid_contact):
    response = client.post(
        "/api/contact",
        json=valid_contact,
    )

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
