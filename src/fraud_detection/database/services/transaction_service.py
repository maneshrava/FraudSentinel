"""Atomic transaction and prediction persistence."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ModelVersion, Prediction, PredictionAuditLog, Transaction


class PersistenceError(RuntimeError):
    pass


def persist_prediction(
    session: Session,
    transaction_reference: str,
    source: str,
    feature_payload: dict[str, object],
    probability: float,
    risk_percentage: float,
    model_version: str,
    threshold_status: str,
    commit: bool = True,
    demo_session_id: str | None = None,
    inference_duration_ms: float | None = None,
) -> tuple[Transaction, Prediction]:
    if not 0.0 <= probability <= 1.0:
        raise PersistenceError("Fraud probability must be within [0, 1].")
    if not 0.0 <= risk_percentage <= 100.0:
        raise PersistenceError("Risk percentage must be within [0, 100].")

    model = session.scalar(
        select(ModelVersion).where(ModelVersion.model_version == model_version)
    )
    if model is None:
        raise PersistenceError("The model version is not registered.")

    existing = session.scalar(
        select(Transaction).where(
            Transaction.transaction_reference == transaction_reference
        )
    )
    if existing:
        transaction = existing
    else:
        transaction = Transaction(
            transaction_reference=transaction_reference,
            transaction_time=float(feature_payload["Time"]),
            amount=float(feature_payload["Amount"]),
            feature_payload=feature_payload,
            source=source,
            status="PROCESSED",
            demo_session_id=demo_session_id,
        )
        session.add(transaction)
        session.flush()

    prediction = Prediction(
        transaction_id=transaction.id,
        model_version_id=model.id,
        fraud_probability=probability,
        risk_percentage=risk_percentage,
        decision_status="THRESHOLD_PENDING",
        threshold_status=threshold_status,
        inference_duration_ms=inference_duration_ms,
        demo_session_id=demo_session_id,
    )
    session.add(prediction)
    session.flush()

    session.add(
        PredictionAuditLog(
            entity_type="prediction",
            entity_id=prediction.id,
            action="CREATED",
            actor_type="API",
            details=f"model_version={model_version}; threshold_status={threshold_status}",
        )
    )
    if commit:
        session.commit()
    return transaction, prediction
