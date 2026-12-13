"""Model version repository operations."""

import hashlib
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ModelVersion


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def register_phase16_model(session: Session, metadata_path: Path, artifact_path: Path) -> ModelVersion:
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    model_version = str(metadata["artifact_version"])
    existing = session.scalar(
        select(ModelVersion).where(ModelVersion.model_version == model_version)
    )
    if existing:
        return existing

    model = ModelVersion(
        model_version=model_version,
        model_name=str(metadata["model_name"]),
        model_family="HistGradientBoostingClassifier",
        calibration_method=str(metadata["calibration"]["method"]),
        artifact_sha256=_sha256(artifact_path),
        metadata_sha256=_sha256(metadata_path),
        status="REGISTERED",
    )
    session.add(model)
    session.flush()
    return model
