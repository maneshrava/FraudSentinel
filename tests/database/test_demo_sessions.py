import asyncio
import tempfile
import unittest
from pathlib import Path

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker

from src.fraud_detection.database.base import Base
from src.fraud_detection.database import models
from src.fraud_detection.database.models import DemoSession, Prediction, Transaction
from src.fraud_detection.database.repositories.model_repository import register_phase16_model
from src.fraud_detection.database.services import demo_service
from src.fraud_detection.database.services.demo_service import DemoSessionManager
from src.fraud_detection.config import ARTIFACT_PATH, METADATA_PATH
from src.fraud_detection.prediction import PredictionEngine


class DemoSessionTests(unittest.TestCase):
    def setUp(self) -> None:
        handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        handle.close()
        self.database_path = Path(handle.name)
        self.engine = create_engine(
            f"sqlite:///{self.database_path.as_posix()}",
            future=True,
        )

        @event.listens_for(self.engine, "connect")
        def enable_foreign_keys(dbapi_connection, connection_record):
            del connection_record
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(
            bind=self.engine,
            class_=Session,
            expire_on_commit=False,
        )
        self.original_session_local = demo_service.SessionLocal
        demo_service.SessionLocal = self.session_factory
        with self.session_factory() as session:
            register_phase16_model(session, METADATA_PATH, ARTIFACT_PATH)
            session.commit()

    def tearDown(self) -> None:
        demo_service.SessionLocal = self.original_session_local
        self.engine.dispose()
        self.database_path.unlink(missing_ok=True)

    def test_resampled_feature_schema_contains_no_target(self) -> None:
        engine = PredictionEngine.load()
        manager = DemoSessionManager(engine)
        frame = manager.source_features.iloc[
            manager._rng.integers(0, len(manager.source_features), size=2)
        ].copy()
        self.assertEqual(len(frame.columns), 30)
        self.assertNotIn("Class", frame.columns)
        self.assertEqual(
            tuple(frame.columns),
            tuple(__import__("src.fraud_detection.config", fromlist=["FEATURE_NAMES"]).FEATURE_NAMES),
        )

    def test_lifecycle_and_duplicate_start(self) -> None:
        async def run() -> None:
            engine = PredictionEngine.load()
            manager = DemoSessionManager(engine)
            first = manager.start(transactions_per_minute=60, batch_size=1)
            demo_id = first["id"]
            with self.assertRaisesRegex(RuntimeError, "already active"):
                manager.start(transactions_per_minute=60, batch_size=1)
            await asyncio.sleep(1.5)
            paused = await manager.pause(demo_id)
            self.assertEqual(paused["status"], "PAUSED")
            resumed = await manager.resume(demo_id)
            self.assertEqual(resumed["status"], "RUNNING")
            stopped = await manager.stop(demo_id)
            self.assertEqual(stopped["status"], "STOPPED")
            reset = manager.reset(demo_id)
            self.assertEqual(reset["generated_count"], 0)

        asyncio.run(run())

    def test_generated_records_are_demo_marked(self) -> None:
        async def run() -> None:
            engine = PredictionEngine.load()
            manager = DemoSessionManager(engine)
            session_status = manager.start(transactions_per_minute=60, batch_size=1)
            await asyncio.sleep(1.5)
            await manager.stop(session_status["id"])

            with self.session_factory() as session:
                transactions = session.scalars(
                    select(Transaction).where(
                        Transaction.demo_session_id == session_status["id"]
                    )
                ).all()
                predictions = session.scalars(
                    select(Prediction).where(
                        Prediction.demo_session_id == session_status["id"]
                    )
                ).all()
            self.assertEqual(len(transactions), 1)
            self.assertEqual(len(predictions), 1)
            self.assertEqual(transactions[0].source, "DEMO")
            self.assertTrue(transactions[0].transaction_reference.startswith("SIM-"))

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
