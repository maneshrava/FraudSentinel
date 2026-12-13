"""Health endpoint."""

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from ..schemas import HealthResponse


router = APIRouter(tags=["Health"])


@router.get(
    "/api/v1/health",
    response_model=HealthResponse,
    summary="API and model health",
)
async def health(request: Request):
    engine = getattr(request.app.state, "prediction_engine", None)
    model_available = engine is not None
    database_available = getattr(request.app.state, "database_available", False)
    payload = {
        "api_status": "ok",
        "model_loading_status": (
            "loaded" if model_available else "unavailable"
        ),
        "model_available": model_available,
        "database_available": database_available,
        "api_version": "21.0.0",
    }
    if not model_available or not database_available:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload,
        )
    return payload
