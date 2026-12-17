"""FastAPI application factory and startup lifecycle."""

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from ..model_loader import ModelArtifactError
from ..prediction import PredictionEngine, PredictionError
from ..database.connection import initialize_database, database_status, SessionLocal
from ..database.repositories.model_repository import register_phase16_model
from ..config import ARTIFACT_PATH, DATA_PATH, METADATA_PATH
from .exceptions import request_validation_handler, structured_error
from .routes.health import router as health_router
from .routes.model import router as model_router
from .routes.predictions import router as predictions_router
from .routes.database import router as database_router
from .routes.demo import router as demo_router
from .routes.auth import router as auth_router
from .dependencies import get_current_user, require_admin
from .auth import require_analyst
from ..database.models import User
from .auth import auth_is_required, hash_password
from ..database.services.demo_service import DemoSessionManager
from ..database.models import DemoSession
from sqlalchemy import func, select, update


API_VERSION = "21.0.0"


def _cors_origins() -> list[str]:
    configured = os.getenv(
        "FRAUD_API_CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
    origins = [origin.strip() for origin in configured.split(",") if origin.strip()]
    if "*" in origins:
        raise RuntimeError("Wildcard CORS origins are not permitted when credentials are enabled.")
    if os.getenv("FRAUD_ENV", "development").lower() == "production":
        if not os.getenv("FRAUD_API_CORS_ORIGINS"):
            raise RuntimeError("Configure explicit FRAUD_API_CORS_ORIGINS in production.")
        if not origins or any(not origin.startswith("https://") for origin in origins):
            raise RuntimeError("Production CORS origins must be explicit HTTPS origins.")
    return origins


def create_app(provided_engine: PredictionEngine | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.prediction_engine = provided_engine
        app.state.model_load_error = None
        if app.state.prediction_engine is None:
            try:
                app.state.prediction_engine = PredictionEngine.load()
            except (ModelArtifactError, FileNotFoundError, OSError) as exc:
                app.state.model_load_error = exc
        app.state.database_available = False
        try:
            initialize_database()
            app.state.database_available = database_status()
            if app.state.database_available:
                if auth_is_required():
                    if len(os.getenv("FRAUD_AUTH_SECRET", "")) < 32:
                        raise RuntimeError("FRAUD_AUTH_SECRET must contain at least 32 characters.")
                    with SessionLocal() as session:
                        user_count = int(session.scalar(select(func.count()).select_from(User)) or 0)
                        if user_count == 0:
                            admin_email = os.getenv("FRAUD_BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
                            admin_password = os.getenv("FRAUD_BOOTSTRAP_ADMIN_PASSWORD", "")
                            if not admin_email or len(admin_password) < 12:
                                raise RuntimeError("Configure FRAUD_BOOTSTRAP_ADMIN_EMAIL and a 12+ character FRAUD_BOOTSTRAP_ADMIN_PASSWORD to create the first administrator.")
                            session.add(User(email=admin_email, password_hash=hash_password(admin_password), role="ADMIN", is_active=True))
                            session.commit()
                with SessionLocal() as session:
                    register_phase16_model(
                        session,
                        METADATA_PATH,
                        ARTIFACT_PATH,
                    )
                    session.commit()
                    session.execute(
                        update(DemoSession)
                        .where(DemoSession.status.in_(["RUNNING", "PAUSED"]))
                        .values(status="STOPPED")
                    )
                    session.commit()
        except Exception as exc:
            app.state.database_load_error = exc
            app.state.database_available = False
        # The simulator is an optional dataset-backed feature. The source CSV is
        # intentionally excluded from Git, so API-only deployments and CI must
        # still be able to start without it.
        app.state.demo_manager = None
        app.state.demo_unavailable_reason = None
        if app.state.prediction_engine is not None and DATA_PATH.is_file():
            try:
                app.state.demo_manager = DemoSessionManager(app.state.prediction_engine)
            except (OSError, ValueError) as exc:
                app.state.demo_unavailable_reason = type(exc).__name__
        elif not DATA_PATH.is_file():
            app.state.demo_unavailable_reason = "DEMO_DATASET_NOT_CONFIGURED"
        yield
        manager = getattr(app.state, "demo_manager", None)
        if manager is not None:
            await manager.shutdown()

    app = FastAPI(
        title="Credit Card Fraud Detection API",
        description=(
            "Research-model inference API using the Phase 16 artifact. "
            "Operational fraud classification is pending threshold validation."
        ),
        version=API_VERSION,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_cors_origins(),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )
    app.add_exception_handler(
        RequestValidationError,
        request_validation_handler,
    )

    async def prediction_error_handler(request, exc):
        del request
        return structured_error(
            503,
            "INFERENCE_FAILURE",
            "The model could not produce a prediction.",
            [{"type": "prediction_failure"}],
        )

    async def runtime_error_handler(request, exc):
        del request
        return structured_error(
            503,
            "MODEL_UNAVAILABLE",
            "The prediction model is unavailable.",
            [],
        )

    app.add_exception_handler(PredictionError, prediction_error_handler)
    app.add_exception_handler(RuntimeError, runtime_error_handler)

    app.include_router(auth_router)
    app.include_router(health_router)
    app.include_router(model_router)
    app.include_router(predictions_router, dependencies=[Depends(require_analyst)])
    app.include_router(database_router, dependencies=[Depends(get_current_user)])
    app.include_router(demo_router, dependencies=[Depends(require_admin)])
    return app


app = create_app()
