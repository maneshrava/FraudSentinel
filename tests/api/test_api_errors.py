import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.fraud_detection.api.main import create_app
from src.fraud_detection.model_loader import ModelArtifactError
from src.fraud_detection.prediction import PredictionEngine


class ApiErrorTests(unittest.TestCase):
    def test_corrupted_artifact_is_reported_as_unavailable(self) -> None:
        with patch(
            "src.fraud_detection.prediction.PredictionEngine.load",
            side_effect=ModelArtifactError("corrupted artifact"),
        ):
            with TestClient(create_app()) as client:
                response = client.get("/api/v1/model")
        self.assertEqual(response.status_code, 503)
        self.assertIn("MODEL_UNAVAILABLE", str(response.json()))

    def test_invalid_json_is_structured_422(self) -> None:
        with TestClient(create_app()) as client:
            response = client.post(
                "/api/v1/predict",
                content="{",
                headers={"Content-Type": "application/json"},
            )
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["error"]["code"], "INVALID_REQUEST")


if __name__ == "__main__":
    unittest.main()
