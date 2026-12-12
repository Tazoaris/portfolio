from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.core.exceptions import (
    internal_exception_handler,
    validation_exception_handler,
)
from app.core.logging import log_event
from app.core.middleware import api_security_middleware
from app.db.database import initialize_database
from app.routes import contact, health


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.contact_mode == "store":
        initialize_database(settings.database_path)

    log_event("application_started")

    try:
        yield
    finally:
        log_event("application_stopped")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    debug=False,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
)

app.middleware("http")(api_security_middleware)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    Exception,
    internal_exception_handler,
)

app.include_router(
    health.router,
    prefix="/api",
    tags=["Health"],
)

app.include_router(
    contact.router,
    prefix="/api",
    tags=["Contact"],
)
