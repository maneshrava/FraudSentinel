"""Safe loading for the packaged fraud pipeline artifact."""

import hashlib
import json
from pathlib import Path

import joblib

from .config import ARTIFACT_PATH, METADATA_PATH, PROJECT_ROOT


class ModelArtifactError(RuntimeError):
    """Raised when a pipeline artifact or metadata bundle is invalid."""


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def load_model_artifact(
    artifact_path: Path = ARTIFACT_PATH,
    metadata_path: Path = METADATA_PATH,
) -> tuple[object, dict[str, object]]:
    resolved_artifact = artifact_path.resolve()
    resolved_metadata = metadata_path.resolve()
    allowed_directory = (PROJECT_ROOT / "artifacts").resolve()

    if allowed_directory not in resolved_artifact.parents:
        raise ModelArtifactError("Model artifact must reside below artifacts/.")
    if allowed_directory not in resolved_metadata.parents:
        raise ModelArtifactError("Metadata must reside below artifacts/.")
    if not resolved_artifact.is_file():
        raise ModelArtifactError(f"Model artifact not found: {resolved_artifact}")
    if not resolved_metadata.is_file():
        raise ModelArtifactError(f"Metadata not found: {resolved_metadata}")

    metadata = json.loads(resolved_metadata.read_text(encoding="utf-8"))
    artifact_hash = metadata.get("artifact_sha256")
    actual_hash = _sha256_file(resolved_artifact)
    if not isinstance(artifact_hash, str) or artifact_hash != actual_hash:
        raise ModelArtifactError("Artifact SHA256 does not match metadata.")

    pipeline = joblib.load(resolved_artifact)
    if not hasattr(pipeline, "predict_proba"):
        raise ModelArtifactError("Loaded artifact does not support predict_proba.")
    return pipeline, metadata
