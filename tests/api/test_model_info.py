import unittest

from fastapi.testclient import TestClient

from src.fraud_detection.api.main import create_app


class ModelInfoTests(unittest.TestCase):
    def test_model_information_is_safe_and_consistent(self) -> None:
        with TestClient(create_app()) as client:
            response = client.get("/api/v1/model")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["model_name"], "Balanced HistGradientBoostingClassifier")
        self.assertEqual(payload["calibration_method"], "sigmoid")
        self.assertEqual(payload["feature_count"], 30)
        self.assertEqual(
            payload["threshold_configuration_status"],
            "PENDING_VALIDATION",
        )
        self.assertTrue(payload["artifact_available"])
        serialized = str(payload)
        self.assertNotIn("C:\\", serialized)
        self.assertNotIn("/Users/", serialized)


if __name__ == "__main__":
    unittest.main()
