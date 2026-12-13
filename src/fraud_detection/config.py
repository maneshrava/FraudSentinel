"""Central configuration for the reusable research pipeline."""

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "creditcard.csv"
ARTIFACT_PATH = PROJECT_ROOT / "artifacts" / "model" / "fraud_pipeline.joblib"
METADATA_PATH = PROJECT_ROOT / "artifacts" / "metadata" / "fraud_pipeline_metadata.json"

EXPECTED_DATA_COLUMNS = ("Time",) + tuple(f"V{i}" for i in range(1, 29)) + ("Amount", "Class")
FEATURE_NAMES = tuple(column for column in EXPECTED_DATA_COLUMNS if column != "Class")
V_FEATURE_NAMES = tuple(f"V{i}" for i in range(1, 29))
SCALED_FEATURE_NAMES = ("Time", "Amount")
DATA_SHA256 = "76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89"

ARTIFACT_VERSION = "phase16-v1"
THRESHOLD_STATUS = "PENDING_VALIDATION"
MODEL_NAME = "Balanced HistGradientBoostingClassifier"
CALIBRATION_METHOD = "sigmoid"
RANDOM_SEED = 42


@dataclass(frozen=True)
class ModelConfig:
    max_iter: int = 200
    learning_rate: float = 0.1
    max_leaf_nodes: int = 31
    l2_regularization: float = 0.0
    class_weight: str = "balanced"
    random_state: int = RANDOM_SEED
    early_stopping: bool = False

    def to_dict(self) -> dict[str, object]:
        return {
            "max_iter": self.max_iter,
            "learning_rate": self.learning_rate,
            "max_leaf_nodes": self.max_leaf_nodes,
            "l2_regularization": self.l2_regularization,
            "class_weight": self.class_weight,
            "random_state": self.random_state,
            "early_stopping": self.early_stopping,
        }
