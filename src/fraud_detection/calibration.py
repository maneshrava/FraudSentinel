"""Sigmoid calibration using explicit group-safe nested folds."""

from collections.abc import Sequence

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import StratifiedGroupKFold

from .preprocessing import build_candidate_pipeline


def build_group_safe_calibration_cv(
    features: pd.DataFrame,
    target: pd.Series,
    groups: np.ndarray,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Create five explicit shuffled, group-safe calibration folds."""
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    folds = list(cv.split(features, target, groups=groups))
    if len(folds) != 5:
        raise RuntimeError("Calibration requires exactly five group-safe folds.")

    for fit_indices, calibration_indices in folds:
        fit_groups = set(groups[fit_indices])
        calibration_groups = set(groups[calibration_indices])
        if fit_groups & calibration_groups:
            raise RuntimeError("A duplicate group crosses a calibration fold.")

    covered = np.sort(np.concatenate([holdout for _, holdout in folds]))
    if not np.array_equal(covered, np.arange(len(features))):
        raise RuntimeError("Calibration folds do not cover every fitting row once.")
    return folds


def build_sigmoid_calibrated_pipeline(
    calibration_cv: Sequence[tuple[np.ndarray, np.ndarray]],
) -> CalibratedClassifierCV:
    """Build the approved sigmoid calibration wrapper."""
    return CalibratedClassifierCV(
        estimator=build_candidate_pipeline(),
        method="sigmoid",
        cv=list(calibration_cv),
        ensemble=False,
        n_jobs=None,
    )
