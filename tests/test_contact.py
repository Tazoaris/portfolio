import sqlite3
from contextlib import closing

import pytest
from app.db.database import connect_database
from app.routes import contact


def test_contact_storage(client, valid_contact, test_settings):
    response = client.post("/api/contact", json=valid_contact)

    assert response.status_code == 200
    assert response.json()["status"] == "stored"

    with closing(connect_database(test_settings.database_path)) as connection:
        row = connection.execute("SELECT * FROM contact_messages").fetchone()

        assert row["name"] == valid_contact["name"]
        assert row["email"] == valid_contact["email"]
        assert row["subject"] == valid_contact["subject"]
        assert row["message"] == valid_contact["message"]
        assert row["is_read"] == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", ""),
        ("name", "a" * 81),
        ("email", "invalid-email"),
        ("subject", "ab"),
        ("subject", "a" * 121),
        ("message", "short"),
        ("message", "a" * 2001),
    ],
)
def test_invalid_contact(client, valid_contact, field, value):
    valid_contact[field] = value

    response = client.post("/api/contact", json=valid_contact)

    assert response.status_code == 422
    assert response.json() == {"detail": "Request validation failed."}


def test_extra_fields_rejected(client, valid_contact):
    valid_contact["admin"] = True

    response = client.post("/api/contact", json=valid_contact)

    assert response.status_code == 422


def test_missing_field(client, valid_contact):
    del valid_contact["email"]

    response = client.post("/api/contact", json=valid_contact)

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("mode", "expected_status"),
    [
        ("disabled", 503),
        ("validate", 200),
    ],
)
def test_contact_modes(
    client,
    valid_contact,
    test_settings,
    monkeypatch,
    mode,
    expected_status,
):
    configuration = test_settings.model_copy(update={"contact_mode": mode})

    monkeypatch.setattr(contact, "settings", configuration)

    response = client.post("/api/contact", json=valid_contact)

    assert response.status_code == expected_status

    if mode == "validate":
        assert response.json()["status"] == "validated"

    with closing(connect_database(test_settings.database_path)) as connection:
        count = connection.execute("SELECT COUNT(*) FROM contact_messages").fetchone()[
            0
        ]

        assert count == 0


def test_database_failure(client, valid_contact, monkeypatch):
    def failing_save(*args, **kwargs):
        raise sqlite3.OperationalError("PRIVATE_DATABASE_ERROR")

    monkeypatch.setattr(contact, "save_message", failing_save)

    response = client.post("/api/contact", json=valid_contact)

    assert response.status_code == 503
    assert "PRIVATE_DATABASE_ERROR" not in response.text
    assert response.headers["cache-control"] == "no-store"
