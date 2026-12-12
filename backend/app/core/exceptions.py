import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import log_event


async def validation_exception_handler(
    _request: Request,
    _exception: RequestValidationError,
) -> JSONResponse:
    """Handle invalid requests without exposing submitted data."""

    log_event(
        "request_validation_failed",
        logging.WARNING,
        status_code=422,
    )

    return JSONResponse(
        status_code=422,
        content={"detail": "Request validation failed."},
        headers={"Cache-Control": "no-store"},
    )


async def internal_exception_handler(
    _request: Request,
    _exception: Exception,
) -> JSONResponse:
    """Handle unexpected errors without exposing internal details."""

    log_event(
        "unexpected_application_error",
        logging.ERROR,
        status_code=500,
        error_type=type(_exception).__name__,
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error."},
        headers={"Cache-Control": "no-store"},
    )
