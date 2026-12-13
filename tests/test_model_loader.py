import hashlib
import json
import unittest
import uuid
from pathlib import Path

import joblib

from src.fraud_detection.config import PROJECT_ROOT
from src.fraud_detection.model_loader import ModelArtifactError, load_model_artifact


class _PredictiveObject:
    def predict_proba(self, frame):
        return None


class ModelLoaderTests(unittest.TestCase):
    def test_matching_hash_loads_and_mismatched_hash_rejected(self) -> None:
        unique = uuid.uuid4().hex
        artifact = PROJECT_ROOT / "artifacts" / "model" / f"test_{unique}.joblib"
        metadata = PROJECT_ROOT / "artifacts" / "metadata" / f"test_{unique}.json"
        artifact.parent.mkdir(parents=True, exist_ok=True)
        metadata.parent.mkdir(parents=True, exist_ok=True)
        try:
            joblib.dump(_PredictiveObject(), artifact)
            digest = hashlib.sha256(artifact.read_bytes()).hexdigest().upper()
            metadata.write_text(
                json.dumps({"artifact_sha256": digest}),
                encoding="utf-8",
            )
            _, loaded_metadata = load_model_artifact(artifact, metadata)
            self.assertEqual(loaded_metadata["artifact_sha256"], digest)

            metadata.write_text(
                json.dumps({"artifact_sha256": "0" * 64}),
                encoding="utf-8",
            )
            with self.assertRaises(ModelArtifactError):
                load_model_artifact(artifact, metadata)
        finally:
            artifact.unlink(missing_ok=True)
            metadata.unlink(missing_ok=True)

    def test_loader_rejects_artifact_outside_artifacts_directory(self) -> None:
        outside = PROJECT_ROOT / "test_outside.joblib"
        with self.assertRaises(ModelArtifactError):
            load_model_artifact(outside, outside.with_suffix(".json"))


if __name__ == "__main__":
    unittest.main()
