"""Reusable single-row and batch prediction engine."""

from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from .model_loader import load_model_artifact
from .validation import DataValidationError, validate_feature_frame, validate_single_transaction


class PredictionError(RuntimeError):
    """Raised when a valid input cannot be scored."""


@dataclass(frozen=True)
class PredictionEngine:
    pipeline: object
    metadata: dict[str, object]

    @classmethod
    def load(cls) -> "PredictionEngine":
        pipeline, metadata = load_model_artifact()
        return cls(pipeline=pipeline, metadata=metadata)

    def predict_single(self, transaction: dict[str, object]) -> dict[str, object]:
        frame = validate_single_transaction(transaction)
        return self.predict_frame(frame).iloc[0].to_dict()

    def predict_frame(self, frame: pd.DataFrame) -> pd.DataFrame:
        validated = validate_feature_frame(frame)
        try:
            probabilities = self.pipeline.predict_proba(validated)[:, 1]
        except Exception as exc:
            raise PredictionError(f"Model prediction failed: {exc}") from exc

        probabilities = np.asarray(probabilities, dtype="float64")
        if probabilities.shape != (len(validated),):
            raise PredictionError("Model returned an unexpected probability shape.")
        if not np.isfinite(probabilities).all():
            raise PredictionError("Model returned non-finite probabilities.")
        if ((probabilities < 0.0) | (probabilities > 1.0)).any():
            raise PredictionError("Model returned probabilities outside [0, 1].")

        timestamp = datetime.now(timezone.utc).isoformat()
        threshold = self.metadata.get("threshold", {})
        model_version = str(self.metadata.get("artifact_version", "unknown"))

        return pd.DataFrame(
            {
                "calibrated_fraud_probability": probabilities,
                "risk_score_percent": probabilities * 100.0,
                "model_version": model_version,
                "prediction_timestamp": timestamp,
                "decision_status": "PENDING_VALIDATION",
                "decision": None,
                "threshold_status": threshold.get("status", "PENDING_VALIDATION"),
            },
            index=validated.index,
        )
