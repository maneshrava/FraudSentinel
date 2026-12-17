"""Database-backed history, alert, and analytics endpoints."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ...database.connection import get_db
from ...database.models import FraudAlert, ModelVersion, Prediction, Transaction, PredictionAuditLog, User
from ..dependencies import require_admin


router = APIRouter(tags=["Database"])

ALLOWED_ALERT_TRANSITIONS = {
    "PENDING_REVIEW": {"UNDER_REVIEW", "CLOSED", "FALSE_POSITIVE"},
    "UNDER_REVIEW": {"CONFIRMED_FRAUD", "FALSE_POSITIVE", "CLOSED"},
}


@router.get("/api/v1/transactions")
async def transaction_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    source: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    demo_session_id: str | None = None,
    session: Session = Depends(get_db),
):
    statement = select(Transaction)
    count_statement = select(func.count()).select_from(Transaction)
    if source:
        statement = statement.where(Transaction.source == source)
        count_statement = count_statement.where(Transaction.source == source)
    if date_from:
        statement = statement.where(Transaction.created_at >= date_from)
        count_statement = count_statement.where(Transaction.created_at >= date_from)
    if date_to:
        statement = statement.where(Transaction.created_at <= date_to)
        count_statement = count_statement.where(Transaction.created_at <= date_to)
    if demo_session_id:
        statement = statement.where(Transaction.demo_session_id == demo_session_id)
        count_statement = count_statement.where(Transaction.demo_session_id == demo_session_id)
    statement = statement.order_by(Transaction.created_at.desc(), Transaction.id.desc())
    statement = statement.offset((page - 1) * page_size).limit(page_size)
    rows = list(session.scalars(statement))
    total = int(session.scalar(count_statement) or 0)
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [
            {
                "id": row.id,
                "transaction_reference": row.transaction_reference,
                "created_at": row.created_at.isoformat(),
                "transaction_time": row.transaction_time,
                "amount": row.amount,
                "source": row.source,
                "status": row.status,
                "demo_session_id": row.demo_session_id,
            }
            for row in rows
        ],
    }


@router.get("/api/v1/transactions/{transaction_id}")
async def transaction_detail(
    transaction_id: str,
    session: Session = Depends(get_db),
):
    transaction = session.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    predictions = []
    for prediction in transaction.predictions:
        predictions.append(
            {
                "id": prediction.id,
                "model_version": prediction.model_version.model_version,
                "fraud_probability": prediction.fraud_probability,
                "risk_percentage": prediction.risk_percentage,
                "decision_status": prediction.decision_status,
                "threshold_status": prediction.threshold_status,
                "created_at": prediction.created_at.isoformat(),
            }
        )
    return {
        "id": transaction.id,
        "transaction_reference": transaction.transaction_reference,
        "created_at": transaction.created_at.isoformat(),
        "transaction_time": transaction.transaction_time,
        "amount": transaction.amount,
        "source": transaction.source,
        "status": transaction.status,
        "demo_session_id": transaction.demo_session_id,
        "feature_payload": transaction.feature_payload,
        "predictions": predictions,
    }


@router.get("/api/v1/predictions")
async def prediction_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    model_version: str | None = None,
    decision_status: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    demo_session_id: str | None = None,
    session: Session = Depends(get_db),
):
    statement = select(Prediction).join(
        ModelVersion,
        Prediction.model_version_id == ModelVersion.id,
    )
    count_statement = select(func.count()).select_from(Prediction)
    if model_version:
        statement = statement.where(ModelVersion.model_version == model_version)
        count_statement = count_statement.join(
            ModelVersion,
            Prediction.model_version_id == ModelVersion.id,
        ).where(ModelVersion.model_version == model_version)
    if decision_status:
        statement = statement.where(Prediction.decision_status == decision_status)
        count_statement = count_statement.where(Prediction.decision_status == decision_status)
    if date_from:
        statement = statement.where(Prediction.created_at >= date_from)
        count_statement = count_statement.where(Prediction.created_at >= date_from)
    if date_to:
        statement = statement.where(Prediction.created_at <= date_to)
        count_statement = count_statement.where(Prediction.created_at <= date_to)
    if demo_session_id:
        statement = statement.where(Prediction.demo_session_id == demo_session_id)
        count_statement = count_statement.where(Prediction.demo_session_id == demo_session_id)
    statement = statement.order_by(Prediction.created_at.desc(), Prediction.id.desc())
    statement = statement.offset((page - 1) * page_size).limit(page_size)
    rows = list(session.scalars(statement))
    total = int(session.scalar(count_statement) or 0)
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [
            {
                "id": row.id,
                "transaction_id": row.transaction_id,
                "model_version": row.model_version.model_version,
                "fraud_probability": row.fraud_probability,
                "risk_percentage": row.risk_percentage,
                "decision_status": row.decision_status,
                "threshold_status": row.threshold_status,
                "created_at": row.created_at.isoformat(),
                "demo_session_id": row.demo_session_id,
                "inference_duration_ms": row.inference_duration_ms,
            }
            for row in rows
        ],
    }


@router.get("/api/v1/predictions/{prediction_id}")
async def prediction_detail(
    prediction_id: str,
    session: Session = Depends(get_db),
):
    prediction = session.get(Prediction, prediction_id)
    if prediction is None:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return {
        "id": prediction.id,
        "transaction": {
            "id": prediction.transaction.id,
            "transaction_reference": prediction.transaction.transaction_reference,
            "created_at": prediction.transaction.created_at.isoformat(),
            "source": prediction.transaction.source,
        },
        "model_version": prediction.model_version.model_version,
        "fraud_probability": prediction.fraud_probability,
        "risk_percentage": prediction.risk_percentage,
        "decision_status": prediction.decision_status,
        "threshold_status": prediction.threshold_status,
        "created_at": prediction.created_at.isoformat(),
        "demo_session_id": prediction.demo_session_id,
        "inference_duration_ms": prediction.inference_duration_ms,
        "feature_payload": prediction.transaction.feature_payload,
    }


@router.get("/api/v1/alerts")
async def alert_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    session: Session = Depends(get_db),
):
    count = int(session.scalar(select(func.count()).select_from(FraudAlert)) or 0)
    statement = (
        select(FraudAlert)
        .order_by(FraudAlert.created_at.desc(), FraudAlert.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = list(session.scalars(statement))
    return {
        "page": page,
        "page_size": page_size,
        "total": count,
        "items": [
            {
                "id": row.id,
                "transaction_id": row.transaction_id,
                "prediction_id": row.prediction_id,
                "alert_status": row.alert_status,
                "review_status": row.review_status,
                "created_at": row.created_at.isoformat(),
                "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else None,
                "reviewer_reference": row.reviewer_reference,
                "review_notes": row.review_notes,
            }
            for row in rows
        ],
    }


@router.patch("/api/v1/alerts/{alert_id}/review")
async def review_alert(
    alert_id: str,
    review_status: str,
    review_notes: str | None = None,
    reviewer_reference: str = "DEMO_USER",
    session: Session = Depends(get_db),
    _admin: User | None = Depends(require_admin),
):
    alert = session.get(FraudAlert, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    allowed = ALLOWED_ALERT_TRANSITIONS.get(alert.review_status, set())
    if review_status not in allowed:
        raise HTTPException(
            status_code=409,
            detail=f"Invalid transition from {alert.review_status} to {review_status}",
        )
    alert.review_status = review_status
    alert.alert_status = review_status
    alert.reviewed_at = datetime.now().astimezone()
    alert.reviewer_reference = reviewer_reference
    alert.review_notes = review_notes
    session.add(
        PredictionAuditLog(
            entity_type="fraud_alert",
            entity_id=alert.id,
            action="REVIEW_UPDATED",
            actor_type="DEMO_USER",
            details=f"review_status={review_status}",
        )
    )
    session.commit()
    return {
        "id": alert.id,
        "review_status": alert.review_status,
        "alert_status": alert.alert_status,
        "reviewed_at": alert.reviewed_at.isoformat(),
        "reviewer_reference": alert.reviewer_reference,
    }


@router.get("/api/v1/analytics/summary")
async def analytics_summary(session: Session = Depends(get_db)):
    total_transactions = int(session.scalar(select(func.count()).select_from(Transaction)) or 0)
    total_predictions = int(session.scalar(select(func.count()).select_from(Prediction)) or 0)
    average_probability = float(
        session.scalar(select(func.avg(Prediction.fraud_probability))) or 0.0
    )
    status_rows = session.execute(
        select(Prediction.decision_status, func.count(Prediction.id))
        .group_by(Prediction.decision_status)
    ).all()
    model_rows = session.execute(
        select(ModelVersion.model_version, func.count(Prediction.id))
        .join(Prediction, Prediction.model_version_id == ModelVersion.id)
        .group_by(ModelVersion.model_version)
    ).all()
    pending_alerts = int(
        session.scalar(
            select(func.count()).select_from(FraudAlert).where(
                FraudAlert.review_status.in_(["PENDING_REVIEW", "UNDER_REVIEW"])
            )
        )
        or 0
    )
    return {
        "total_transactions": total_transactions,
        "total_predictions": total_predictions,
        "average_fraud_probability": average_probability,
        "prediction_counts_by_status": {
            str(status): int(count) for status, count in status_rows
        },
        "model_version_distribution": {
            str(version): int(count) for version, count in model_rows
        },
        "pending_review_alerts": pending_alerts,
    }
