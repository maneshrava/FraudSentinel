import unittest

import numpy as np
import pandas as pd

from src.fraud_detection.config import FEATURE_NAMES, V_FEATURE_NAMES
from src.fraud_detection.preprocessing import (
    build_candidate_pipeline,
    build_preprocessing,
)


def sample_frame(rows: int = 300) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    values = {"Time": rng.uniform(0, 172792, rows)}
    for feature in V_FEATURE_NAMES:
        values[feature] = rng.normal(0, 1, rows)
    values["Amount"] = rng.uniform(0, 25000, rows)
    return pd.DataFrame(values).loc[:, list(FEATURE_NAMES)]


class PreprocessingTests(unittest.TestCase):
    def test_feature_order_and_passthrough(self) -> None:
        frame = sample_frame()
        preprocessor = build_preprocessing().fit(frame)
        transformed = preprocessor.transform(frame)

        self.assertEqual(transformed.shape, (300, 30))
        np.testing.assert_allclose(
            transformed[:, 1:29],
            frame.loc[:, list(V_FEATURE_NAMES)].to_numpy(),
            rtol=0.0,
            atol=1e-12,
        )

    def test_scalers_are_fitted_only_on_training_columns(self) -> None:
        frame = sample_frame()
        fit_frame = frame.iloc[:200].copy()
        preprocessor = build_preprocessing().fit(fit_frame)
        time_scaler = preprocessor.named_transformers_["scale_time"]
        amount_scaler = preprocessor.named_transformers_["scale_amount"]

        np.testing.assert_allclose(time_scaler.mean_, fit_frame["Time"].mean())
        np.testing.assert_allclose(amount_scaler.mean_, fit_frame["Amount"].mean())

    def test_candidate_configuration(self) -> None:
        pipeline = build_candidate_pipeline()
        classifier = pipeline.named_steps["classifier"]
        self.assertEqual(classifier.max_iter, 200)
        self.assertEqual(classifier.learning_rate, 0.1)
        self.assertEqual(classifier.max_leaf_nodes, 31)
        self.assertEqual(classifier.l2_regularization, 0.0)
        self.assertEqual(classifier.class_weight, "balanced")
        self.assertEqual(classifier.random_state, 42)
        self.assertFalse(classifier.early_stopping)


if __name__ == "__main__":
    unittest.main()
