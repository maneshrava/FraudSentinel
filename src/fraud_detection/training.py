"""Training entry point for the reusable research pipeline."""

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from .calibration import (
    build_group_safe_calibration_cv,
    build_sigmoid_calibrated_pipeline,
)
from .config import (
    ARTIFACT_PATH,
    ARTIFACT_VERSION,
    CALIBRATION_METHOD,
    DATA_PATH,
    DATA_SHA256,
    EXPECTED_DATA_COLUMNS,
    FEATURE_NAMES,
    METADATA_PATH,
    MODEL_NAME,
    ModelConfig,
    RANDOM_SEED,
    THRESHOLD_STATUS,
)


class TrainingDataError(RuntimeError):
    """Raised when the source dataset does not match the approved schema."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def assign_exact_duplicate_groups(data: pd.DataFrame) -> np.ndarray:
    """Assign exact complete-row duplicate groups, including the label."""
    row_hashes = pd.util.hash_pandas_object(
        data, index=False, categorize=True
    ).to_numpy()
    group_ids = np.empty(len(data), dtype=np.int64)
    lookup: dict[int, list[int]] = {}
    representatives: list[int] = []

    for position, row_hash in enumerate(row_hashes):
        candidates = lookup.setdefault(int(row_hash), [])
        matched_group = None
        for group_id in candidates:
            if data.iloc[position].equals(data.iloc[representatives[group_id]]):
                matched_group = group_id
                break
        if matched_group is None:
            matched_group = len(representatives)
            representatives.append(position)
            candidates.append(matched_group)
        group_ids[position] = matched_group
    return group_ids


def load_training_data(data_path: Path = DATA_PATH) -> tuple[pd.DataFrame, pd.Series]:
    actual_sha256 = sha256_file(data_path)
    if actual_sha256 != DATA_SHA256:
        raise TrainingDataError(
            f"Dataset SHA256 mismatch: expected {DATA_SHA256}, got {actual_sha256}"
        )

    data = pd.read_csv(data_path)
    if tuple(data.columns) != EXPECTED_DATA_COLUMNS:
        raise TrainingDataError(
            f"Dataset schema mismatch. Expected {list(EXPECTED_DATA_COLUMNS)} "
            f"but found {list(data.columns)}."
        )
    if data.isna().any().any():
        raise TrainingDataError("Dataset contains missing values.")

    features = data.loc[:, list(FEATURE_NAMES)].copy()
    target = data["Class"].astype("int64").copy()
    if not set(target.unique()).issubset({0, 1}):
        raise TrainingDataError("Target 'Class' must contain only 0 and 1.")
    try:
        numeric_features = features.to_numpy(dtype="float64", copy=False)
    except (TypeError, ValueError) as exc:
        raise TrainingDataError("All inference features must be numeric.") from exc
    if not np.isfinite(numeric_features).all():
        raise TrainingDataError("Inference features must contain only finite values.")
    return features, target


def create_approved_outer_split(
    features: pd.DataFrame,
    target: pd.Series,
    data: pd.DataFrame,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    groups = assign_exact_duplicate_groups(data)
    split = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_SEED,
    )
    training_indices, test_indices = next(split.split(features, target, groups=groups))
    if set(groups[training_indices]) & set(groups[test_indices]):
        raise TrainingDataError("Approved outer split crosses exact duplicate groups.")
    return training_indices, test_indices, groups


def train_candidate_artifact(
    data_path: Path = DATA_PATH,
    artifact_path: Path = ARTIFACT_PATH,
    metadata_path: Path = METADATA_PATH,
) -> dict[str, object]:
    features, target = load_training_data(data_path)
    data = pd.read_csv(data_path)
    training_indices, test_indices, groups = create_approved_outer_split(
        features, target, data
    )

    outer_training_features = features.iloc[training_indices].copy()
    outer_training_target = target.iloc[training_indices].copy()
    outer_training_groups = groups[training_indices]

    calibration_cv = build_group_safe_calibration_cv(
        outer_training_features,
        outer_training_target,
        outer_training_groups,
    )
    calibrated_pipeline = build_sigmoid_calibrated_pipeline(calibration_cv)
    calibrated_pipeline.fit(outer_training_features, outer_training_target)

    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(calibrated_pipeline, artifact_path, compress=3)
    artifact_sha256 = sha256_file(artifact_path)

    model_config = ModelConfig()
    metadata: dict[str, object] = {
        "artifact_version": ARTIFACT_VERSION,
        "model_name": MODEL_NAME,
        "model_config": model_config.to_dict(),
        "calibration": {
            "method": CALIBRATION_METHOD,
            "ensemble": False,
            "folds": 5,
            "shuffle": True,
            "random_seed": RANDOM_SEED,
        },
        "feature_names": list(FEATURE_NAMES),
        "scaled_features": ["Time", "Amount"],
        "passthrough_features": list(FEATURE_NAMES)[1:-1],
        "threshold": {
            "status": THRESHOLD_STATUS,
            "configured_value": None,
        },
        "training": {
            "data_sha256": sha256_file(data_path),
            "outer_training_rows": len(training_indices),
            "outer_training_fraud_rows": int(
                outer_training_target.to_numpy().sum()
            ),
            "outer_test_rows_excluded": len(test_indices),
            "outer_test_used_for_training_or_calibration": False,
        },
        "artifact_sha256": artifact_sha256,
        "creation_timestamp": datetime.now(timezone.utc).isoformat(),
        "package_versions": {
            "python": sys.version.split()[0],
            "numpy": __import__("numpy").__version__,
            "pandas": __import__("pandas").__version__,
            "scikit-learn": __import__("sklearn").__version__,
            "joblib": __import__("joblib").__version__,
        },
    }
    metadata_path.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    return metadata
