import argparse
import json
from contextlib import closing

from app.core.config import settings
from app.db.database import connect_database, purge_expired


def print_record(row) -> None:
    print(json.dumps(dict(row), indent=2, ensure_ascii=True))


def list_messages(limit: int) -> None:
    with closing(connect_database(settings.database_path)) as connection:
        rows = connection.execute(
            """
            SELECT id, subject, created_at, is_read
            FROM contact_messages
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        if not rows:
            print("No messages found.")
            return

        for row in rows:
            print_record(row)


def read_message(message_id: int) -> None:
    with closing(connect_database(settings.database_path)) as connection, connection:
        row = connection.execute(
            "SELECT * FROM contact_messages WHERE id = ?",
            (message_id,),
        ).fetchone()

        if row is None:
            raise SystemExit("Message not found.")

        connection.execute(
            "UPDATE contact_messages SET is_read = 1 WHERE id = ?",
            (message_id,),
        )

    record = dict(row)
    record["is_read"] = 1
    print(json.dumps(record, indent=2, ensure_ascii=True))


def delete_message(message_id: int) -> None:
    with closing(connect_database(settings.database_path)) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM contact_messages WHERE id = ?",
            (message_id,),
        )

        if cursor.rowcount != 1:
            raise SystemExit("Message not found.")

    print("Message deleted.")


def show_stats() -> None:
    with closing(connect_database(settings.database_path)) as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS total,
                   COUNT(CASE WHEN is_read = 0 THEN 1 END) AS unread
            FROM contact_messages
            """
        ).fetchone()

    print_record(row)
    print("Capacity:", settings.contact_max_messages)
    print("Retention days:", settings.contact_retention_days)


def main() -> None:
    parser = argparse.ArgumentParser(description="Portfolio contact administration")

    groups = parser.add_subparsers(dest="group", required=True)
    messages = groups.add_parser("messages")

    commands = messages.add_subparsers(dest="command", required=True)

    list_parser = commands.add_parser("list")
    list_parser.add_argument("--limit", type=int, default=20)

    read_parser = commands.add_parser("read")
    read_parser.add_argument("id", type=int)

    delete_parser = commands.add_parser("delete")
    delete_parser.add_argument("id", type=int)

    commands.add_parser("stats")
    commands.add_parser("purge")

    args = parser.parse_args()

    if not settings.database_path.is_file():
        raise SystemExit("Contact database unavailable.")

    if args.command == "list":
        if not 1 <= args.limit <= 100:
            parser.error("Limit must be between 1 and 100.")

        list_messages(args.limit)

    elif args.command == "read":
        read_message(args.id)

    elif args.command == "delete":
        delete_message(args.id)

    elif args.command == "stats":
        show_stats()

    elif args.command == "purge":
        count = purge_expired(
            settings.database_path,
            settings.contact_retention_days,
        )
        print("Expired messages deleted:", count)


if __name__ == "__main__":
    main()
