import unittest

import pandas as pd
from fastapi.testclient import TestClient

from src.fraud_detection.api.main import create_app


def valid_transaction() -> dict[str, object]:
    data = pd.read_csv("data/creditcard.csv")
    frame = data.drop(columns=["Class"]).iloc[0].copy()
    return frame.to_dict()


class PredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client_context = TestClient(create_app())
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_context.__exit__(None, None, None)

    def test_valid_single_prediction(self) -> None:
        response = self.client.post("/api/v1/predict", json=valid_transaction())
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("request_id", payload)
        self.assertIn("model_version", payload)
        self.assertGreaterEqual(payload["fraud_probability"], 0.0)
        self.assertLessEqual(payload["fraud_probability"], 1.0)
        self.assertEqual(payload["decision_status"], "THRESHOLD_PENDING")
        self.assertIn("not configured", payload["message"])

    def test_missing_feature_is_422(self) -> None:
        transaction = valid_transaction()
        del transaction["Amount"]
        response = self.client.post("/api/v1/predict", json=transaction)
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["error"]["code"], "INVALID_REQUEST")

    def test_extra_feature_is_422(self) -> None:
        transaction = valid_transaction()
        transaction["unexpected"] = 1.0
        response = self.client.post("/api/v1/predict", json=transaction)
        self.assertEqual(response.status_code, 422)

    def test_null_is_422(self) -> None:
        transaction = valid_transaction()
        transaction["V1"] = None
        response = self.client.post("/api/v1/predict", json=transaction)
        self.assertEqual(response.status_code, 422)

    def test_nan_is_422(self) -> None:
        transaction = valid_transaction()
        transaction["V1"] = "NaN"
        response = self.client.post("/api/v1/predict", json=transaction)
        self.assertEqual(response.status_code, 422)

    def test_infinity_is_422(self) -> None:
        transaction = valid_transaction()
        transaction["V1"] = "Infinity"
        response = self.client.post("/api/v1/predict", json=transaction)
        self.assertEqual(response.status_code, 422)

    def test_string_instead_of_number_is_422(self) -> None:
        transaction = valid_transaction()
        transaction["Amount"] = "10.00"
        response = self.client.post("/api/v1/predict", json=transaction)
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
