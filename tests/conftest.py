import pytest
from app import main
from app.core.config import settings
from app.routes import contact
from fastapi.testclient import TestClient


@pytest.fixture
def valid_contact():
    return {
        "name": "Test User",
        "email": "test@example.com",
        "subject": "Automated test",
        "message": "Testing the portfolio contact endpoint.",
    }


@pytest.fixture
def test_settings(tmp_path, monkeypatch):
    configuration = settings.model_copy(
        update={
            "environment": "testing",
            "contact_mode": "store",
            "database_path": tmp_path / "contacts.db",
            "contact_max_messages": 1000,
            "contact_retention_days": 90,
        }
    )

    monkeypatch.setattr(main, "settings", configuration)
    monkeypatch.setattr(contact, "settings", configuration)

    return configuration


@pytest.fixture
def client(test_settings):
    with TestClient(main.app) as test_client:
        yield test_client
