"""Transaction and analytics repository operations."""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import FraudAlert, ModelVersion, Prediction, Transaction


def list_transactions(
    session: Session,
    page: int,
    page_size: int,
    source: str | None,
    date_from: datetime | None,
    date_to: datetime | None,
) -> tuple[list[Transaction], int]:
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
    statement = statement.order_by(Transaction.created_at.desc(), Transaction.id.desc())
    statement = statement.offset((page - 1) * page_size).limit(page_size)
    return list(session.scalars(statement)), int(session.scalar(count_statement) or 0)


def get_transaction(session: Session, transaction_id: str) -> Transaction | None:
    return session.get(Transaction, transaction_id)


def list_predictions(
    session: Session,
    page: int,
    page_size: int,
    model_version: str | None,
    decision_status: str | None,
    date_from: datetime | None,
    date_to: datetime | None,
) -> tuple[list[Prediction], int]:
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
        count_statement = count_statement.where(
            Prediction.decision_status == decision_status
        )
    if date_from:
        statement = statement.where(Prediction.created_at >= date_from)
        count_statement = count_statement.where(Prediction.created_at >= date_from)
    if date_to:
        statement = statement.where(Prediction.created_at <= date_to)
        count_statement = count_statement.where(Prediction.created_at <= date_to)
    statement = statement.order_by(Prediction.created_at.desc(), Prediction.id.desc())
    statement = statement.offset((page - 1) * page_size).limit(page_size)
    return list(session.scalars(statement)), int(session.scalar(count_statement) or 0)
