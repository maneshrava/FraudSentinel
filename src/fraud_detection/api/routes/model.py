"""Model information endpoint."""

from fastapi import APIRouter, Depends

from ...prediction import PredictionEngine
from ..dependencies import get_prediction_engine
from ..schemas import ModelInfoResponse


router = APIRouter(tags=["Model"])


@router.get(
    "/api/v1/model",
    response_model=ModelInfoResponse,
    summary="Safe model metadata",
)
async def model_info(
    engine: PredictionEngine = Depends(get_prediction_engine),
) -> ModelInfoResponse:
    metadata = engine.metadata
    threshold = metadata.get("threshold", {})
    calibration = metadata.get("calibration", {})
    return ModelInfoResponse(
        model_name=str(metadata.get("model_name", "unknown")),
        model_version=str(metadata.get("artifact_version", "unknown")),
        model_family="HistGradientBoostingClassifier",
        calibration_method=str(calibration.get("method", "unknown")),
        feature_count=len(metadata.get("feature_names", [])),
        threshold_configuration_status=str(
            threshold.get("status", "PENDING_VALIDATION")
        ),
        artifact_available=True,
    )
