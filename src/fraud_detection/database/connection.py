"""SQLAlchemy engine and session management."""

from collections.abc import Iterator
import os


from sqlalchemy import create_engine, event, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .config import get_database_url


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
    del connection_record
    if dbapi_connection.__class__.__module__.startswith("sqlite3"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


engine = create_engine(
    get_database_url(),
    future=True,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def initialize_database() -> None:
    if os.getenv("FRAUD_ENV", "development").lower() == "production":
        # Production schema changes must be applied explicitly with
        # "alembic upgrade head" during release, never implicitly at startup.
        if not inspect(engine).has_table("alembic_version"):
            raise RuntimeError(
                "Production database is not migrated. Run 'alembic upgrade head' before startup."
            )
        return

    from .base import Base
    from . import models

    del models
    Base.metadata.create_all(bind=engine)


def database_status() -> bool:
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        return True
    except Exception:
        return False
