"""Prediction service that adapts the Phase 16 engine to API schemas."""

from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd

from ...prediction import PredictionEngine, PredictionError
from ...database.services.transaction_service import persist_prediction
from ..schemas import TransactionFeatures


class PredictionService:
    def __init__(self, engine: PredictionEngine, session=None) -> None:
        self.engine = engine
        self.session = session

    def predict_one(self, transaction: TransactionFeatures) -> dict[str, object]:
        request_id = str(uuid4())
        try:
            result = self.engine.predict_single(transaction.model_dump())
        except Exception as exc:
            raise PredictionError(f"Prediction failed: {exc}") from exc

        timestamp = str(result["prediction_timestamp"])
        probability = float(result["calibrated_fraud_probability"])
        persisted = None
        if self.session is not None:
            transaction, persisted = persist_prediction(
                session=self.session,
                transaction_reference=request_id,
                source="API",
                feature_payload=transaction.model_dump(),
                probability=probability,
                risk_percentage=float(result["risk_score_percent"]),
                model_version=str(result["model_version"]),
                threshold_status="PENDING_VALIDATION",
            )
        return {
            "request_id": request_id,
            "model_version": str(result["model_version"]),
            "prediction_timestamp": timestamp,
            "fraud_probability": probability,
            "risk_percentage": float(result["risk_score_percent"]),
            "decision_status": "THRESHOLD_PENDING",
            "message": "Operational classification is not configured.",
            "transaction_id": transaction.id if self.session is not None else None,
            "prediction_id": persisted.id if persisted is not None else None,
        }

    def predict_batch(
        self,
        transactions: list[TransactionFeatures],
    ) -> dict[str, object]:
        batch_request_id = str(uuid4())
        frame = pd.DataFrame(
            [transaction.model_dump() for transaction in transactions]
        )
        try:
            result_frame = self.engine.predict_frame(frame)
        except Exception as exc:
            raise PredictionError(f"Batch prediction failed: {exc}") from exc

        timestamp = datetime.now(timezone.utc).isoformat()
        predictions = []
        for row in result_frame.to_dict(orient="records"):
            prediction_request_id = str(uuid4())
            transaction_record = None
            prediction_record = None
            if self.session is not None:
                transaction_record, prediction_record = persist_prediction(
                    session=self.session,
                    transaction_reference=prediction_request_id,
                    source="API",
                    feature_payload=(
                        transactions[len(predictions)].model_dump()
                    ),
                    probability=float(row["calibrated_fraud_probability"]),
                    risk_percentage=float(row["risk_score_percent"]),
                    model_version=str(row["model_version"]),
                    threshold_status="PENDING_VALIDATION",
                    commit=False,
                )
            predictions.append(
                {
                    "request_id": prediction_request_id,
                    "model_version": str(row["model_version"]),
                    "prediction_timestamp": str(row["prediction_timestamp"]),
                    "fraud_probability": float(row["calibrated_fraud_probability"]),
                    "risk_percentage": float(row["risk_score_percent"]),
                    "decision_status": "THRESHOLD_PENDING",
                    "message": "Operational classification is not configured.",
                    "transaction_id": (
                        transaction_record.id if transaction_record is not None else None
                    ),
                    "prediction_id": (
                        prediction_record.id if prediction_record is not None else None
                    ),
                }
            )
        if self.session is not None:
            self.session.commit()
        return {
            "request_id": batch_request_id,
            "model_version": (
                str(result_frame.iloc[0]["model_version"]) if not result_frame.empty else ""
            ),
            "prediction_timestamp": timestamp,
            "count": len(predictions),
            "predictions": predictions,
        }
