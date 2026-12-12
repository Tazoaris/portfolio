#!/usr/bin/env bash

set -euo pipefail
umask 077

cd "$(dirname "${BASH_SOURCE[0]}")/.."

BACKUP_DIR="${BACKUP_DIR:-$HOME/.local/share/portfolio/backups}"

mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"

TEMP_FILE="$(mktemp "$BACKUP_DIR/.contacts-XXXXXXXX")"
FINAL_FILE="$BACKUP_DIR/contacts-$TIMESTAMP-$(basename "$TEMP_FILE").db"

trap 'rm -f -- "$TEMP_FILE"' EXIT

docker compose exec -T backend python - > "$TEMP_FILE" <<'PY'
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.config import settings

if not settings.database_path.is_file():
    raise SystemExit("Source database unavailable.")

with TemporaryDirectory() as directory:
    destination = Path(directory) / "backup.db"

    with (
        closing(sqlite3.connect(
            settings.database_path.as_uri() + "?mode=ro",
            uri=True,
            timeout=5,
        )) as source,
        closing(sqlite3.connect(destination)) as target,
    ):
        source.backup(target)

        result = target.execute(
            "PRAGMA integrity_check"
        ).fetchone()

        if result != ("ok",):
            raise SystemExit("Backup integrity check failed.")

    sys.stdout.buffer.write(destination.read_bytes())
PY

test -s "$TEMP_FILE"

mv -- "$TEMP_FILE" "$FINAL_FILE"

echo "Backup created: $FINAL_FILE"

stat -c 'Permissions: %a | Size: %s bytes' "$FINAL_FILE"
