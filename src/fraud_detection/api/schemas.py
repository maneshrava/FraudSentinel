"""Pydantic request and response schemas for the Phase 17 API."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


MAX_BATCH_SIZE = 1024


def validate_finite_real(value: Any) -> float:
    if isinstance(value, bool) or isinstance(value, str) or value is None:
        raise ValueError("value must be a finite numeric value")
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("value must be a finite numeric value") from exc
    if numeric != numeric or numeric in (float("inf"), float("-inf")):
        raise ValueError("value must be finite")
    return numeric


class TransactionFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Time: float
    V1: float
    V2: float
    V3: float
    V4: float
    V5: float
    V6: float
    V7: float
    V8: float
    V9: float
    V10: float
    V11: float
    V12: float
    V13: float
    V14: float
    V15: float
    V16: float
    V17: float
    V18: float
    V19: float
    V20: float
    V21: float
    V22: float
    V23: float
    V24: float
    V25: float
    V26: float
    V27: float
    V28: float
    Amount: float

    @field_validator("*", mode="before")
    @classmethod
    def finite_numeric_fields(cls, value: Any) -> float:
        return validate_finite_real(value)

    @field_validator("Time", "Amount")
    @classmethod
    def reject_negative_values(cls, value: float) -> float:
        if value < 0:
            raise ValueError("value must be non-negative")
        return value


class BatchPredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transactions: list[TransactionFeatures] = Field(
        min_length=1,
        max_length=MAX_BATCH_SIZE,
    )


class PredictionResponse(BaseModel):
    request_id: str
    model_version: str
    prediction_timestamp: str
    fraud_probability: float
    risk_percentage: float
    decision_status: str
    message: str
    transaction_id: str | None = None
    prediction_id: str | None = None


class BatchPredictionResponse(BaseModel):
    request_id: str
    model_version: str
    prediction_timestamp: str
    count: int
    predictions: list[PredictionResponse]


class HealthResponse(BaseModel):
    api_status: str
    model_loading_status: str
    model_available: bool
    database_available: bool
    api_version: str


class ModelInfoResponse(BaseModel):
    model_name: str
    model_version: str
    model_family: str
    calibration_method: str
    feature_count: int
    threshold_configuration_status: str
    artifact_available: bool


class DemoSessionStartRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transactions_per_minute: int = Field(default=12, ge=1, le=60)
    batch_size: int = Field(default=4, ge=1, le=32)


class DemoSessionResponse(BaseModel):
    id: str
    status: str
    transactions_per_minute: int
    batch_size: int
    generated_count: int
    successful_count: int
    failed_count: int
    average_inference_duration_ms: float | None
    p95_inference_duration_ms: float | None
    last_error: str | None
    started_at: str | None
    paused_at: str | None
    stopped_at: str | None
