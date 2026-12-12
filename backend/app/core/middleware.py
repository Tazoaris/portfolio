import logging
from collections.abc import Awaitable, Callable

from fastapi import Request
from fastapi.responses import JSONResponse, Response

from app.core.exceptions import internal_exception_handler
from app.core.logging import log_event


async def api_security_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Enforce API request formats and cache restrictions."""

    is_api_request = request.url.path.startswith("/api/")

    if request.url.path == "/api/contact" and request.method == "POST":
        content_type = (
            request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        )

        if content_type != "application/json":
            log_event(
                "unsupported_content_type",
                logging.WARNING,
                status_code=415,
            )

            return JSONResponse(
                status_code=415,
                content={"detail": "Unsupported media type."},
                headers={"Cache-Control": "no-store"},
            )

    try:
        response = await call_next(request)
    # Security boundary: sanitize unexpected request errors.
    except Exception as exception:  # noqa: BLE001
        response = await internal_exception_handler(request, exception)

    if is_api_request:
        response.headers["Cache-Control"] = "no-store"

    return response
