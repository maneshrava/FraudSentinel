"""Training-only preprocessing for the reproducible candidate pipeline."""

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import SCALED_FEATURE_NAMES, V_FEATURE_NAMES


def build_preprocessing() -> ColumnTransformer:
    """Build exact Time/Amount scaling with V1-V28 passthrough."""
    return ColumnTransformer(
        [
            ("scale_time", StandardScaler(), ["Time"]),
            ("pca_passthrough", "passthrough", list(V_FEATURE_NAMES)),
            ("scale_amount", StandardScaler(), ["Amount"]),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def build_candidate_pipeline() -> Pipeline:
    """Build the uncalibrated Balanced HistGradientBoosting pipeline."""
    from sklearn.ensemble import HistGradientBoostingClassifier

    classifier = HistGradientBoostingClassifier(
        max_iter=200,
        learning_rate=0.1,
        max_leaf_nodes=31,
        l2_regularization=0.0,
        class_weight="balanced",
        random_state=42,
        early_stopping=False,
    )
    return Pipeline(
        [
            ("preprocess", build_preprocessing()),
            ("classifier", classifier),
        ]
    )
