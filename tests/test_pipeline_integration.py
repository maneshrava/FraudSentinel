import hashlib
import unittest
from pathlib import Path

import pandas as pd

from src.fraud_detection.config import (
    ARTIFACT_PATH,
    DATA_PATH,
)
from src.fraud_detection.prediction import PredictionEngine


class PipelineIntegrationTests(unittest.TestCase):
    def test_source_csv_sha256(self) -> None:
        expected = "76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89"
        actual = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest().upper()
        self.assertEqual(actual, expected)

    @unittest.skipUnless(ARTIFACT_PATH.is_file(), "Artifact is not trained yet")
    def test_save_reload_and_single_prediction(self) -> None:
        engine = PredictionEngine.load()
        data = pd.read_csv(DATA_PATH)
        frame = data.drop(columns=["Class"]).iloc[:1].copy()
        result = engine.predict_single(frame.iloc[0].to_dict())
        self.assertIn("calibrated_fraud_probability", result)
        self.assertGreaterEqual(result["calibrated_fraud_probability"], 0.0)
        self.assertLessEqual(result["calibrated_fraud_probability"], 1.0)
        self.assertEqual(result["decision_status"], "PENDING_VALIDATION")

    @unittest.skipUnless(ARTIFACT_PATH.is_file(), "Artifact is not trained yet")
    def test_save_reload_and_batch_prediction(self) -> None:
        engine = PredictionEngine.load()
        data = pd.read_csv(DATA_PATH)
        frame = data.drop(columns=["Class"]).iloc[:5].copy()
        result = engine.predict_frame(frame)
        self.assertEqual(len(result), 5)
        self.assertTrue(
            result["calibrated_fraud_probability"].between(0.0, 1.0).all()
        )
        self.assertTrue(
            (result["decision_status"] == "PENDING_VALIDATION").all()
        )


if __name__ == "__main__":
    unittest.main()
