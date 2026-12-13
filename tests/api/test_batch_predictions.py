import unittest

import pandas as pd
from fastapi.testclient import TestClient

from src.fraud_detection.api.main import create_app


def transactions(count: int = 3) -> list[dict[str, object]]:
    data = pd.read_csv("data/creditcard.csv")
    frame = data.drop(columns=["Class"]).iloc[:count]
    return frame.to_dict(orient="records")


class BatchPredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client_context = TestClient(create_app())
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_context.__exit__(None, None, None)

    def test_valid_batch_preserves_count_and_order(self) -> None:
        response = self.client.post(
            "/api/v1/predict/batch",
            json={"transactions": transactions(3)},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 3)
        self.assertEqual(len(payload["predictions"]), 3)
        for prediction in payload["predictions"]:
            self.assertEqual(prediction["decision_status"], "THRESHOLD_PENDING")
            self.assertGreaterEqual(prediction["fraud_probability"], 0.0)
            self.assertLessEqual(prediction["fraud_probability"], 1.0)

    def test_empty_batch_is_422(self) -> None:
        response = self.client.post(
            "/api/v1/predict/batch",
            json={"transactions": []},
        )
        self.assertEqual(response.status_code, 422)

    def test_invalid_transaction_rejects_entire_batch(self) -> None:
        rows = transactions(2)
        del rows[1]["Amount"]
        response = self.client.post(
            "/api/v1/predict/batch",
            json={"transactions": rows},
        )
        self.assertEqual(response.status_code, 422)

    def test_batch_limit_is_enforced(self) -> None:
        row = transactions(1)[0]
        response = self.client.post(
            "/api/v1/predict/batch",
            json={"transactions": [row] * 1025},
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
