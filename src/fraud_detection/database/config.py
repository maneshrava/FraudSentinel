"""Database configuration."""

import os
from pathlib import Path

from ..config import PROJECT_ROOT


RUNTIME_DATA_DIR = PROJECT_ROOT / "runtime-data"
DEFAULT_DATABASE_PATH = RUNTIME_DATA_DIR / "fraud.db"


def get_database_url() -> str:
    configured = os.getenv("FRAUD_DATABASE_URL")
    if configured:
        return configured
    RUNTIME_DATA_DIR.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DATABASE_PATH.as_posix()}"
