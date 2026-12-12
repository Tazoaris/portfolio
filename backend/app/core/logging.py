import json
import logging
from datetime import UTC, datetime

logger = logging.getLogger("portfolio.security")

logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)


def log_event(
    event: str,
    level: int = logging.INFO,
    *,
    status_code: int | None = None,
    error_type: str | None = None,
) -> None:
    """Record a structured event without request contents."""

    record = {
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        "level": logging.getLevelName(level),
        "service": "portfolio-backend",
        "event": event,
    }

    if status_code is not None:
        record["status_code"] = status_code

    if error_type is not None:
        record["error_type"] = error_type

    logger.log(
        level,
        json.dumps(record, ensure_ascii=True),
    )
