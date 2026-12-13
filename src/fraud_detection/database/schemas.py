"""Public database record schemas."""

from datetime import datetime

from pydantic import BaseModel


class TransactionSummary(BaseModel):
    id: str
    transaction_reference: str
    created_at: datetime
    transaction_time: float | None
    amount: float | None
    source: str
    status: str


class PredictionSummary(BaseModel):
    id: str
    transaction_id: str
    model_version_id: str
    model_version: str
    fraud_probability: float
    risk_percentage: float
    decision_status: str
    threshold_status: str
    created_at: datetime


class TransactionDetail(TransactionSummary):
    predictions: list[PredictionSummary]


class AlertSummary(BaseModel):
    id: str
    transaction_id: str
    prediction_id: str
    alert_status: str
    review_status: str
    created_at: datetime
    reviewed_at: datetime | None
    reviewer_reference: str | None
    review_notes: str | None


class AnalyticsSummary(BaseModel):
    total_transactions: int
    total_predictions: int
    average_fraud_probability: float
    prediction_counts_by_status: dict[str, int]
    model_version_distribution: dict[str, int]
    pending_review_alerts: int
