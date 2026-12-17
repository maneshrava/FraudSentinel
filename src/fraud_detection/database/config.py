"""Database configuration."""

import os
from pathlib import Path

from ..config import PROJECT_ROOT


RUNTIME_DATA_DIR = PROJECT_ROOT / "runtime-data"
DEFAULT_DATABASE_PATH = RUNTIME_DATA_DIR / "fraud.db"


def get_database_url() -> str:
    configured = os.getenv("FRAUD_DATABASE_URL")
    if configured:
        if os.getenv("FRAUD_ENV", "development").lower() == "production" and not configured.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")):
            raise RuntimeError("Production requires a PostgreSQL FRAUD_DATABASE_URL.")
        # Most managed PostgreSQL providers publish postgresql:// URLs. Use
        # psycopg 3 explicitly so the selected driver is deterministic.
        if configured.startswith("postgres://"):
            configured = "postgresql+psycopg://" + configured.removeprefix("postgres://")
        elif configured.startswith("postgresql://"):
            configured = "postgresql+psycopg://" + configured.removeprefix("postgresql://")
        if (
            os.getenv("FRAUD_ENV", "development").lower() == "production"
            and configured.startswith("postgresql+psycopg://")
            and "sslmode=" not in configured
        ):
            configured += ("&" if "?" in configured else "?") + "sslmode=require"
        return configured
    if os.getenv("FRAUD_ENV", "development").lower() == "production":
        raise RuntimeError("FRAUD_DATABASE_URL must be configured in production.")
    RUNTIME_DATA_DIR.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DATABASE_PATH.as_posix()}"
