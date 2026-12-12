import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Settings(BaseModel):
    """Validated application configuration."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    environment: Literal["development", "testing", "production"]
    app_name: str = Field(min_length=1, max_length=80)
    contact_mode: Literal["validate", "disabled", "store"]
    database_path: Path
    contact_retention_days: int = Field(ge=1, le=365)
    contact_max_messages: int = Field(ge=1, le=10000)


def load_settings() -> Settings:
    """Load configuration from environment variables."""

    return Settings(
        environment=os.getenv("APP_ENV", "development"),
        app_name=os.getenv("APP_NAME", "Portfolio API"),
        contact_mode=os.getenv("CONTACT_MODE", "validate"),
        contact_retention_days=os.getenv("CONTACT_RETENTION_DAYS", "90"),
        contact_max_messages=os.getenv("CONTACT_MAX_MESSAGES", "1000"),
        database_path=Path(os.getenv("DATABASE_PATH", "backend/data/contacts.db")),
    )


settings = load_settings()
