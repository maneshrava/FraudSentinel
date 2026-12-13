"""Create isolated Phase 20 browser-test records."""

import json
import os
from pathlib import Path
import urllib.request
import sys

import pandas as pd

project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))
if not os.environ.get("FRAUD_DATABASE_URL"):
    test_database = project_root / "runtime-data" / "phase20-test.db"
    os.environ["FRAUD_DATABASE_URL"] = (
        f"sqlite:///{test_database.as_posix()}"
    )
data = pd.read_csv(project_root / "data" / "creditcard.csv")
transaction = data.drop(columns=["Class"]).iloc[0].to_dict()
request = urllib.request.Request(
    f"{os.environ.get('PLAYWRIGHT_BACKEND_URL', 'http://127.0.0.1:8000')}/api/v1/predict",
    data=json.dumps(transaction).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(request, timeout=30) as response:
    prediction_response = json.loads(response.read().decode("utf-8"))

from src.fraud_detection.database.connection import SessionLocal
from src.fraud_detection.database.models import FraudAlert, Prediction

with SessionLocal() as session:
    prediction = session.get(Prediction, prediction_response["prediction_id"])
    if prediction is None:
        raise RuntimeError("The setup prediction was not persisted.")
    existing = (
        session.query(FraudAlert)
        .filter(FraudAlert.prediction_id == prediction.id)
        .first()
    )
    if existing is None:
        session.add(
            FraudAlert(
                transaction_id=prediction.transaction_id,
                prediction_id=prediction.id,
                alert_status="PENDING_REVIEW",
                review_status="PENDING_REVIEW",
                reviewer_reference=None,
                review_notes="Explicit Phase 20 browser-test review fixture",
            )
        )
        session.commit()

print("Phase 20 isolated browser fixture ready")
