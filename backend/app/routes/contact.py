import logging
import sqlite3

from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.core.logging import log_event
from app.db.database import StorageFullError, save_message
from app.schemas.contact import ContactRequest

router = APIRouter()


@router.post("/contact")
def submit_contact(contact: ContactRequest):
    if settings.contact_mode == "disabled":
        log_event(
            "contact_service_disabled",
            logging.WARNING,
            status_code=503,
        )

        raise HTTPException(
            status_code=503,
            detail="Contact service unavailable.",
        )

    if settings.contact_mode == "store":
        try:
            save_message(
                settings.database_path,
                contact.name,
                str(contact.email),
                contact.subject,
                contact.message,
                retention_days=settings.contact_retention_days,
                max_messages=settings.contact_max_messages,
            )

        except StorageFullError:
            log_event(
                "contact_storage_capacity_reached",
                logging.WARNING,
                status_code=503,
            )

            raise HTTPException(
                status_code=503,
                detail="Contact service unavailable.",
            ) from None

        except sqlite3.Error as exception:
            log_event(
                "database_operation_failed",
                logging.ERROR,
                status_code=503,
                error_type=type(exception).__name__,
            )

            raise HTTPException(
                status_code=503,
                detail="Contact service unavailable.",
            ) from None

        log_event(
            "contact_message_stored",
            status_code=200,
        )

        return {
            "status": "stored",
            "message": "Contact message saved successfully.",
        }

    return {
        "status": "validated",
        "message": "Contact form validation successful.",
    }
