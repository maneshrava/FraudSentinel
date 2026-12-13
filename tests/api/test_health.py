import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.fraud_detection.api.main import create_app
from src.fraud_detection.model_loader import ModelArtifactError


class HealthTests(unittest.TestCase):
    def test_real_app_health_is_loaded(self) -> None:
        with TestClient(create_app()) as client:
            response = client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["model_available"])
        self.assertEqual(payload["model_loading_status"], "loaded")

    def test_missing_artifact_reports_unavailable(self) -> None:
        with patch(
            "src.fraud_detection.prediction.PredictionEngine.load",
            side_effect=ModelArtifactError("artifact missing"),
        ):
            with TestClient(create_app()) as client:
                response = client.get("/api/v1/health")
        self.assertEqual(response.status_code, 503)
        payload = response.json()
        self.assertFalse(payload["model_available"])
        self.assertEqual(payload["model_loading_status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
