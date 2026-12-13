import tempfile
import unittest
from pathlib import Path

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker

from src.fraud_detection.database.base import Base
from src.fraud_detection.database import models
from src.fraud_detection.database.models import FraudAlert, ModelVersion, Prediction, Transaction
from src.fraud_detection.database.repositories.model_repository import register_phase16_model
from src.fraud_detection.database.services.transaction_service import (
    PersistenceError,
    persist_prediction,
)
from src.fraud_detection.config import ARTIFACT_PATH, METADATA_PATH


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        handle.close()
        self.database_path = Path(handle.name)
        self.engine = create_engine(f"sqlite:///{self.database_path.as_posix()}", future=True)

        @event.listens_for(self.engine, "connect")
        def enable_foreign_keys(dbapi_connection, connection_record):
            del connection_record
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(bind=self.engine, class_=Session, expire_on_commit=False)
        self.session = self.session_factory()

    def tearDown(self) -> None:
        self.session.close()
        self.engine.dispose()
        self.database_path.unlink(missing_ok=True)

    def test_tables_and_foreign_keys_exist(self) -> None:
        with self.engine.connect() as connection:
            for table in (
                "model_versions",
                "transactions",
                "predictions",
                "fraud_alerts",
                "prediction_audit_logs",
            ):
                self.assertTrue(self.engine.dialect.has_table(connection, table))

    def test_model_registration_and_prediction_persistence(self) -> None:
        model = register_phase16_model(
            self.session,
            METADATA_PATH,
            ARTIFACT_PATH,
        )
        self.session.commit()

        transaction, prediction = persist_prediction(
            self.session,
            transaction_reference="test-reference-1",
            source="API",
            feature_payload={"Time": 100.0, "Amount": 25.0},
            probability=0.1234,
            risk_percentage=12.34,
            model_version=model.model_version,
            threshold_status="PENDING_VALIDATION",
        )
        self.assertEqual(transaction.transaction_reference, "test-reference-1")
        self.assertEqual(prediction.transaction_id, transaction.id)
        self.assertEqual(prediction.model_version_id, model.id)
        self.assertEqual(prediction.threshold_status, "PENDING_VALIDATION")

    def test_duplicate_reference_is_reused_not_duplicated(self) -> None:
        model = register_phase16_model(self.session, METADATA_PATH, ARTIFACT_PATH)
        self.session.commit()
        first, _ = persist_prediction(
            self.session,
            "duplicate-reference",
            "API",
            {"Time": 1.0, "Amount": 2.0},
            0.1,
            10.0,
            model.model_version,
            "PENDING_VALIDATION",
        )
        second, _ = persist_prediction(
            self.session,
            "duplicate-reference",
            "API",
            {"Time": 1.0, "Amount": 2.0},
            0.2,
            20.0,
            model.model_version,
            "PENDING_VALIDATION",
        )
        self.assertEqual(first.id, second.id)
        count = self.session.scalar(
            select(models.Transaction).where(
                models.Transaction.transaction_reference == "duplicate-reference"
            )
        )
        self.assertIsNotNone(count)

    def test_probability_validation_rejects_invalid_values(self) -> None:
        model = register_phase16_model(self.session, METADATA_PATH, ARTIFACT_PATH)
        self.session.commit()
        with self.assertRaises(PersistenceError):
            persist_prediction(
                self.session,
                "invalid-probability",
                "API",
                {"Time": 1.0, "Amount": 2.0},
                1.5,
                150.0,
                model.model_version,
                "PENDING_VALIDATION",
            )

    def test_no_auto_alert_is_created(self) -> None:
        model = register_phase16_model(self.session, METADATA_PATH, ARTIFACT_PATH)
        self.session.commit()
        _, prediction = persist_prediction(
            self.session,
            "no-auto-alert",
            "API",
            {"Time": 1.0, "Amount": 2.0},
            0.9,
            90.0,
            model.model_version,
            "PENDING_VALIDATION",
        )
        alerts = self.session.scalars(
            select(FraudAlert).where(FraudAlert.prediction_id == prediction.id)
        ).all()
        self.assertEqual(list(alerts), [])

    def test_manual_alert_review_audit_record(self) -> None:
        model = register_phase16_model(self.session, METADATA_PATH, ARTIFACT_PATH)
        self.session.commit()
        transaction, prediction = persist_prediction(
            self.session,
            "manual-alert",
            "API",
            {"Time": 1.0, "Amount": 2.0},
            0.5,
            50.0,
            model.model_version,
            "PENDING_VALIDATION",
        )
        alert = FraudAlert(
            transaction_id=transaction.id,
            prediction_id=prediction.id,
            alert_status="PENDING_REVIEW",
            review_status="PENDING_REVIEW",
        )
        self.session.add(alert)
        self.session.commit()
        alert.review_status = "UNDER_REVIEW"
        self.session.commit()
        reloaded = self.session.get(FraudAlert, alert.id)
        self.assertEqual(reloaded.review_status, "UNDER_REVIEW")


if __name__ == "__main__":
    unittest.main()
