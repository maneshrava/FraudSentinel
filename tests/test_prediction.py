import unittest

import numpy as np
import pandas as pd

from src.fraud_detection.config import ARTIFACT_VERSION, FEATURE_NAMES
from src.fraud_detection.prediction import PredictionEngine
from src.fraud_detection.validation import DataValidationError


class _FixedProbabilityPipeline:
    def predict_proba(self, frame: pd.DataFrame) -> np.ndarray:
        probabilities = np.linspace(0.05, 0.95, len(frame))
        return np.column_stack([1.0 - probabilities, probabilities])


class PredictionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = PredictionEngine(
            pipeline=_FixedProbabilityPipeline(),
            metadata={
                "artifact_version": ARTIFACT_VERSION,
                "threshold": {
                    "status": "PENDING_VALIDATION",
                    "configured_value": None,
                },
            },
        )

    def test_single_prediction_output_is_pending(self) -> None:
        transaction = {}
        for column in FEATURE_NAMES:
            transaction[column] = 0.0
        result = self.engine.predict_single(transaction)
        self.assertIn("calibrated_fraud_probability", result)
        self.assertEqual(result["decision_status"], "PENDING_VALIDATION")
        self.assertIsNone(result["decision"])
        self.assertEqual(result["threshold_status"], "PENDING_VALIDATION")

    def test_batch_preserves_row_order(self) -> None:
        frame = pd.DataFrame(
            [
                {column: 0.0 for column in FEATURE_NAMES},
                {column: 1.0 for column in FEATURE_NAMES},
            ],
            index=[42, 99],
        )
        result = self.engine.predict_frame(frame)
        self.assertEqual(result.index.tolist(), [42, 99])
        self.assertEqual(len(result), 2)
        self.assertTrue(
            ((result["calibrated_fraud_probability"] >= 0.0)
             & (result["calibrated_fraud_probability"] <= 1.0)).all()
        )

    def test_invalid_batch_rejected(self) -> None:
        frame = pd.DataFrame(
            [{column: 0.0 for column in FEATURE_NAMES}]
        ).drop(columns=["Amount"])
        with self.assertRaises(DataValidationError):
            self.engine.predict_frame(frame)

    def test_repeated_inference_is_consistent(self) -> None:
        frame = pd.DataFrame(
            [{column: 0.25 for column in FEATURE_NAMES}],
            index=[7],
        )
        first = self.engine.predict_frame(frame)
        second = self.engine.predict_frame(frame)
        np.testing.assert_array_equal(
            first["calibrated_fraud_probability"].to_numpy(),
            second["calibrated_fraud_probability"].to_numpy(),
        )


if __name__ == "__main__":
    unittest.main()
