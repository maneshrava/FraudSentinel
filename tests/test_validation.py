import math
import unittest

import pandas as pd

from src.fraud_detection.config import FEATURE_NAMES
from src.fraud_detection.validation import (
    DataValidationError,
    validate_feature_frame,
    validate_single_transaction,
)


def valid_frame(rows: int = 2) -> pd.DataFrame:
    values = {}
    for column in FEATURE_NAMES:
        if column == "Time":
            values[column] = [float(index) for index in range(rows)]
        elif column == "Amount":
            values[column] = [10.0 + index for index in range(rows)]
        else:
            values[column] = [float(index) * 0.01 for index in range(rows)]
    return pd.DataFrame(values)


class FeatureValidationTests(unittest.TestCase):
    def test_exact_features_validate(self) -> None:
        frame = valid_frame()
        validated = validate_feature_frame(frame)
        self.assertEqual(tuple(validated.columns), FEATURE_NAMES)

    def test_missing_column_rejected(self) -> None:
        frame = valid_frame().drop(columns=["Amount"])
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_extra_column_rejected(self) -> None:
        frame = valid_frame()
        frame["Class"] = 0
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_empty_batch_rejected(self) -> None:
        with self.assertRaises(DataValidationError):
            validate_feature_frame(pd.DataFrame(columns=FEATURE_NAMES))

    def test_null_rejected(self) -> None:
        frame = valid_frame()
        frame.loc[0, "V1"] = None
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_nan_rejected(self) -> None:
        frame = valid_frame()
        frame.loc[0, "V2"] = math.nan
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_infinity_rejected(self) -> None:
        frame = valid_frame()
        frame.loc[0, "V3"] = math.inf
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_string_numeric_value_rejected(self) -> None:
        frame = valid_frame()
        frame["Amount"] = frame["Amount"].astype("object")
        frame.loc[0, "Amount"] = "10.00"
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_negative_amount_rejected(self) -> None:
        frame = valid_frame()
        frame.loc[0, "Amount"] = -1.0
        with self.assertRaises(DataValidationError):
            validate_feature_frame(frame)

    def test_class_rejected_for_single_transaction(self) -> None:
        transaction = valid_frame(1).iloc[0].to_dict()
        transaction["Class"] = 1
        with self.assertRaises(DataValidationError):
            validate_single_transaction(transaction)


if __name__ == "__main__":
    unittest.main()
