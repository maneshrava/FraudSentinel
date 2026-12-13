"""Single and batch prediction endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...prediction import PredictionEngine, PredictionError
from ..dependencies import get_prediction_engine
from ..dependencies import get_database_session
from ..schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    PredictionResponse,
    TransactionFeatures,
)
from ..services.prediction_service import PredictionService


router = APIRouter(tags=["Predictions"])


@router.post(
    "/api/v1/predict",
    response_model=PredictionResponse,
    summary="Predict one research-schema transaction",
)
async def predict_one(
    transaction: TransactionFeatures,
    engine: PredictionEngine = Depends(get_prediction_engine),
    session: Session = Depends(get_database_session),
) -> PredictionResponse:
    try:
        result = PredictionService(engine, session).predict_one(transaction)
    except PredictionError:
        raise
    except Exception as exc:
        raise PredictionError(f"Unexpected prediction failure: {exc}") from exc
    return PredictionResponse.model_validate(result)


@router.post(
    "/api/v1/predict/batch",
    response_model=BatchPredictionResponse,
    summary="Predict a bounded all-or-nothing batch",
)
async def predict_batch(
    request: BatchPredictionRequest,
    engine: PredictionEngine = Depends(get_prediction_engine),
    session: Session = Depends(get_database_session),
) -> BatchPredictionResponse:
    try:
        result = PredictionService(engine, session).predict_batch(request.transactions)
    except PredictionError:
        raise
    except Exception as exc:
        raise PredictionError(f"Unexpected batch prediction failure: {exc}") from exc
    return BatchPredictionResponse.model_validate(result)
