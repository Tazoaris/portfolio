import sqlite3
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK(length(name) BETWEEN 2 AND 80),
    email TEXT NOT NULL CHECK(length(email) BETWEEN 1 AND 254),
    subject TEXT NOT NULL CHECK(length(subject) BETWEEN 3 AND 120),
    message TEXT NOT NULL CHECK(length(message) BETWEEN 10 AND 2000),
    created_at TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0 CHECK(is_read IN (0, 1))
) STRICT;

CREATE INDEX IF NOT EXISTS idx_contact_created_at
ON contact_messages(created_at);
"""


class StorageFullError(Exception):
    """The configured message capacity has been reached."""


def connect_database(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA secure_delete = ON")
    return connection


def initialize_database(path: Path) -> None:
    with closing(connect_database(path)) as connection, connection:
        connection.executescript(SCHEMA)

    path.chmod(0o600)


def retention_cutoff(days: int) -> str:
    return (datetime.now(UTC) - timedelta(days=days)).isoformat(timespec="seconds")


def purge_expired(path: Path, retention_days: int) -> int:
    with closing(connect_database(path)) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM contact_messages WHERE created_at < ?",
            (retention_cutoff(retention_days),),
        )
        return cursor.rowcount


def save_message(
    path: Path,
    name: str,
    email: str,
    subject: str,
    message: str,
    *,
    retention_days: int = 90,
    max_messages: int = 1000,
) -> int:
    created_at = datetime.now(UTC).isoformat(timespec="seconds")

    with closing(connect_database(path)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")

        connection.execute(
            "DELETE FROM contact_messages WHERE created_at < ?",
            (retention_cutoff(retention_days),),
        )

        count = connection.execute("SELECT COUNT(*) FROM contact_messages").fetchone()[
            0
        ]

        if count >= max_messages:
            raise StorageFullError("Message capacity reached.")

        cursor = connection.execute(
            """
                INSERT INTO contact_messages (
                    name, email, subject, message, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
            (name, email, subject, message, created_at),
        )

        message_id = cursor.lastrowid

        if message_id is None:
            raise RuntimeError("Message insertion failed.")

    return message_id
