import unittest

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.fraud_detection.calibration import (
    build_group_safe_calibration_cv,
    build_sigmoid_calibrated_pipeline,
)
from src.fraud_detection.config import FEATURE_NAMES, V_FEATURE_NAMES


class CalibrationTests(unittest.TestCase):
    def test_sigmoid_calibrator_configuration(self) -> None:
        rng = np.random.default_rng(42)
        rows = 500
        values = {"Time": rng.uniform(0, 1000, rows)}
        for feature in V_FEATURE_NAMES:
            values[feature] = rng.normal(0, 1, rows)
        values["Amount"] = rng.uniform(0, 1000, rows)
        features = pd.DataFrame(values).loc[:, list(FEATURE_NAMES)]
        target = pd.Series([1 if index % 20 == 0 else 0 for index in range(rows)])
        groups = np.arange(rows)

        inner_cv = list(
            StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
            .split(features, target, groups=groups)
        )
        calibrated = build_sigmoid_calibrated_pipeline(inner_cv)
        self.assertEqual(calibrated.method, "sigmoid")
        self.assertFalse(calibrated.ensemble)
        self.assertEqual(len(calibrated.cv), 5)

    def test_explicit_cv_has_no_group_overlap(self) -> None:
        rng = np.random.default_rng(42)
        rows = 100
        values = {"Time": rng.uniform(0, 1000, rows)}
        for feature in V_FEATURE_NAMES:
            values[feature] = rng.normal(0, 1, rows)
        values["Amount"] = rng.uniform(0, 1000, rows)
        features = pd.DataFrame(values).loc[:, list(FEATURE_NAMES)]
        target = pd.Series([1 if index % 10 == 0 else 0 for index in range(rows)])
        groups = np.repeat(np.arange(20), 5)

        folds = build_group_safe_calibration_cv(features, target, groups)
        self.assertEqual(len(folds), 5)
        for fit_indices, holdout_indices in folds:
            self.assertFalse(
                set(groups[fit_indices]) & set(groups[holdout_indices])
            )


if __name__ == "__main__":
    unittest.main()
