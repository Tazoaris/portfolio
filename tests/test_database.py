from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, datetime, timedelta

import pytest
from app.db.database import (
    StorageFullError,
    connect_database,
    initialize_database,
    save_message,
)


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "contacts.db"
    initialize_database(path)
    return path


def insert_message(database, **kwargs):
    return save_message(
        database,
        "Test User",
        "test@example.com",
        "Database test",
        "Testing database functionality.",
        **kwargs,
    )


def count_messages(database):
    with closing(connect_database(database)) as connection:
        return connection.execute("SELECT COUNT(*) FROM contact_messages").fetchone()[0]


def test_database_permissions(database):
    assert database.stat().st_mode & 0o777 == 0o600


def test_message_insertion(database):
    message_id = insert_message(database)

    assert message_id > 0
    assert count_messages(database) == 1


def test_database_reinitialization(database):
    insert_message(database)

    initialize_database(database)

    assert count_messages(database) == 1


def test_parameterized_queries(database):
    subject = "Test'; DROP TABLE contact_messages; --"

    save_message(
        database,
        "Test User",
        "test@example.com",
        subject,
        "Testing parameterized SQL queries.",
    )

    with closing(connect_database(database)) as connection:
        row = connection.execute("SELECT subject FROM contact_messages").fetchone()

        assert row["subject"] == subject

    assert count_messages(database) == 1


def test_capacity_limit(database):
    insert_message(database, max_messages=1)

    with pytest.raises(StorageFullError):
        insert_message(database, max_messages=1)

    assert count_messages(database) == 1


def test_retention_policy(database):
    insert_message(database)

    expired = (datetime.now(UTC) - timedelta(days=91)).isoformat(timespec="seconds")

    with closing(connect_database(database)) as connection, connection:
        connection.execute(
            "UPDATE contact_messages SET created_at = ?",
            (expired,),
        )

    insert_message(
        database,
        retention_days=90,
        max_messages=1,
    )

    assert count_messages(database) == 1

    with closing(connect_database(database)) as connection:
        row = connection.execute("SELECT created_at FROM contact_messages").fetchone()

        assert row["created_at"] > expired


def test_concurrent_capacity_enforcement(database):
    def worker(_):
        try:
            insert_message(database, max_messages=3)
            return True
        except StorageFullError:
            return False

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(worker, range(8)))

    assert sum(results) == 3
    assert count_messages(database) == 3
