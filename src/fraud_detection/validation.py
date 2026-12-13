"""Strict input validation for research-schema fraud inference."""

import math
import numbers

import pandas as pd

from .config import FEATURE_NAMES


class DataValidationError(ValueError):
    """Raised when an input does not satisfy the research data contract."""


def validate_feature_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Return an exact-copy frame in the approved feature order."""
    if not isinstance(frame, pd.DataFrame):
        raise DataValidationError("Input must be a pandas DataFrame.")
    if frame.empty:
        raise DataValidationError("Input batch must contain at least one row.")

    actual = tuple(frame.columns)
    missing = [name for name in FEATURE_NAMES if name not in actual]
    extra = [name for name in actual if name not in FEATURE_NAMES]
    if missing or extra or set(actual) != set(FEATURE_NAMES):
        raise DataValidationError(
            f"Invalid feature schema. Missing: {missing or 'none'}; "
            f"extra: {extra or 'none'}."
        )

    ordered = frame.loc[:, list(FEATURE_NAMES)].copy()
    for column in FEATURE_NAMES:
        for position, value in ordered[column].items():
            if isinstance(value, (bool, pd.NA.__class__)):
                raise DataValidationError(
                    f"Invalid value in column '{column}' at row index {position!r}: "
                    "null and boolean values are not numeric."
                )
            if not isinstance(value, numbers.Real):
                raise DataValidationError(
                    f"Invalid value in column '{column}' at row index {position!r}: "
                    "value must be a numeric real."
                )
            numeric_value = float(value)
            if not math.isfinite(numeric_value):
                raise DataValidationError(
                    f"Invalid value in column '{column}' at row index {position!r}: "
                    "value must be finite."
                )

    if (ordered["Time"] < 0).any():
        raise DataValidationError("Column 'Time' contains a negative value.")
    if (ordered["Amount"] < 0).any():
        raise DataValidationError("Column 'Amount' contains a negative value.")

    for column in FEATURE_NAMES:
        ordered[column] = pd.to_numeric(ordered[column], errors="raise").astype("float64")
    return ordered


def validate_single_transaction(transaction: dict[str, object]) -> pd.DataFrame:
    """Validate one single-row transaction mapping."""
    if not isinstance(transaction, dict):
        raise DataValidationError("A single transaction must be a mapping.")
    if "Class" in transaction:
        raise DataValidationError(
            "Column 'Class' is a training label and must not be supplied for inference."
        )
    frame = pd.DataFrame([transaction])
    return validate_feature_frame(frame)
