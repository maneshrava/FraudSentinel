"""FastAPI dependency providers."""

from fastapi import Request
from sqlalchemy.orm import Session

from ..prediction import PredictionEngine
from ..database.connection import get_db


def get_prediction_engine(request: Request) -> PredictionEngine:
    engine = getattr(request.app.state, "prediction_engine", None)
    if engine is None:
        raise RuntimeError("Prediction engine is unavailable")
    return engine


def get_database_session() -> Session:
    yield from get_db()


from .auth import get_current_user, require_admin
