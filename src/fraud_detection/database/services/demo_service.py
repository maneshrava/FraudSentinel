"""Controlled local demo-session lifecycle and genuine model inference."""

import asyncio
import math
import time
from uuid import uuid4

import numpy as np
import pandas as pd
from sqlalchemy import delete, select

from ...config import DATA_PATH, FEATURE_NAMES
from ...prediction import PredictionEngine
from ..connection import SessionLocal
from ..models import DemoSession, FraudAlert, Prediction, Transaction
from .transaction_service import persist_prediction


class DemoSessionError(RuntimeError):
    pass


class DemoSessionManager:
    def __init__(self, engine: PredictionEngine) -> None:
        self.engine = engine
        self.task: asyncio.Task[None] | None = None
        data = pd.read_csv(DATA_PATH)
        self.source_features = data.loc[:, list(FEATURE_NAMES)].copy()
        self._rng = np.random.default_rng(42)

    def _active_session(self) -> DemoSession | None:
        with SessionLocal() as session:
            return session.scalar(
                select(DemoSession)
                .where(DemoSession.status.in_(["RUNNING", "PAUSED"]))
                .order_by(DemoSession.created_at.desc())
                .limit(1)
            )

    def start(self, transactions_per_minute: int, batch_size: int) -> DemoSession:
        if self.task is not None and not self.task.done():
            raise DemoSessionError("A demo session is already active.")
        if self._active_session() is not None:
            raise DemoSessionError("A demo session is already active.")

        with SessionLocal() as session:
            demo = DemoSession(
                status="RUNNING",
                transactions_per_minute=transactions_per_minute,
                batch_size=batch_size,
                generated_count=0,
                successful_count=0,
                failed_count=0,
                total_inference_duration_ms=0.0,
                inference_duration_samples=[],
                started_at=pd.Timestamp.now(tz="UTC").to_pydatetime(),
            )
            session.add(demo)
            session.commit()
            demo_id = demo.id

        self.task = asyncio.create_task(self._run(demo_id))
        return self.status(demo_id)

    async def pause(self, demo_id: str) -> DemoSession:
        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None:
                raise DemoSessionError("Demo session not found.")
            if demo.status != "RUNNING":
                raise DemoSessionError("Only a running demo session can be paused.")
            demo.status = "PAUSED"
            demo.paused_at=pd.Timestamp.now(tz="UTC").to_pydatetime()
            session.commit()
        return self.status(demo_id)

    async def resume(self, demo_id: str) -> DemoSession:
        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None:
                raise DemoSessionError("Demo session not found.")
            if demo.status != "PAUSED":
                raise DemoSessionError("Only a paused demo session can be resumed.")
            demo.status = "RUNNING"
            demo.paused_at = None
            session.commit()
        return self.status(demo_id)

    async def stop(self, demo_id: str) -> DemoSession:
        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None:
                raise DemoSessionError("Demo session not found.")
            if demo.status not in {"RUNNING", "PAUSED"}:
                raise DemoSessionError("Demo session is not active.")
            demo.status = "STOPPED"
            demo.stopped_at=pd.Timestamp.now(tz="UTC").to_pydatetime()
            session.commit()
        if self.task is not None and not self.task.done():
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        self.task = None
        return self.status(demo_id)

    def reset(self, demo_id: str) -> dict[str, object]:
        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None:
                raise DemoSessionError("Demo session not found.")
            if demo.status in {"RUNNING", "PAUSED"}:
                raise DemoSessionError("Stop the demo session before resetting it.")

            transaction_ids = select(Transaction.id).where(
                Transaction.demo_session_id == demo_id
            )
            session.execute(
                delete(FraudAlert).where(FraudAlert.transaction_id.in_(transaction_ids))
            )
            session.execute(
                delete(Prediction).where(Prediction.demo_session_id == demo_id)
            )
            session.execute(
                delete(Transaction).where(Transaction.demo_session_id == demo_id)
            )
            demo.generated_count = 0
            demo.successful_count = 0
            demo.failed_count = 0
            demo.total_inference_duration_ms = 0.0
            demo.inference_duration_samples = []
            demo.last_error = None
            demo.status = "STOPPED"
            demo.started_at = None
            demo.paused_at = None
            demo.stopped_at = None
            session.commit()
        return self.status(demo_id)

    def status(self, demo_id: str) -> dict[str, object]:
        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None:
                raise DemoSessionError("Demo session not found.")
            samples = list(demo.inference_duration_samples or [])
            average = (
                sum(samples) / len(samples)
                if samples
                else None
            )
            p95 = None
            if samples:
                ordered = sorted(samples)
                p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]
            return {
                "id": demo.id,
                "status": demo.status,
                "transactions_per_minute": demo.transactions_per_minute,
                "batch_size": demo.batch_size,
                "generated_count": demo.generated_count,
                "successful_count": demo.successful_count,
                "failed_count": demo.failed_count,
                "average_inference_duration_ms": average,
                "p95_inference_duration_ms": p95,
                "last_error": demo.last_error,
                "started_at": demo.started_at.isoformat() if demo.started_at else None,
                "paused_at": demo.paused_at.isoformat() if demo.paused_at else None,
                "stopped_at": demo.stopped_at.isoformat() if demo.stopped_at else None,
            }

    async def shutdown(self) -> None:
        if self.task is not None and not self.task.done():
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        self.task = None

    async def _run(self, demo_id: str) -> None:
        while True:
            with SessionLocal() as session:
                demo = session.get(DemoSession, demo_id)
                if demo is None or demo.status == "STOPPED":
                    return
                if demo.status == "PAUSED":
                    await asyncio.sleep(0.25)
                    continue
                rate = demo.transactions_per_minute
                batch_size = demo.batch_size

            await asyncio.sleep(batch_size / rate * 60.0)
            await asyncio.to_thread(self._execute_batch, demo_id)

    def _execute_batch(self, demo_id: str) -> None:
        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None or demo.status != "RUNNING":
                return
            batch_size = demo.batch_size

        indices = self._rng.integers(
            0,
            len(self.source_features),
            size=batch_size,
        )
        frame = self.source_features.iloc[indices].copy()
        frame = frame.reset_index(drop=True)

        started = time.perf_counter()
        try:
            result = self.engine.predict_frame(frame)
        except Exception:
            elapsed = (time.perf_counter() - started) * 1000.0
            with SessionLocal() as session:
                demo = session.get(DemoSession, demo_id)
                if demo is not None:
                    demo.generated_count += batch_size
                    demo.failed_count += batch_size
                    demo.last_error = "Inference batch failed."
                    session.commit()
            del elapsed
            return

        elapsed_ms = (time.perf_counter() - started) * 1000.0
        per_row_ms = elapsed_ms / batch_size

        with SessionLocal() as session:
            demo = session.get(DemoSession, demo_id)
            if demo is None:
                return
            try:
                for position, row in enumerate(result.to_dict(orient="records")):
                    feature_payload = frame.iloc[position].to_dict()
                    persist_prediction(
                        session=session,
                        transaction_reference=f"SIM-{demo_id[:8]}-{uuid4()}",
                        source="DEMO",
                        feature_payload=feature_payload,
                        probability=float(row["calibrated_fraud_probability"]),
                        risk_percentage=float(row["risk_score_percent"]),
                        model_version=str(row["model_version"]),
                        threshold_status="PENDING_VALIDATION",
                        commit=False,
                        demo_session_id=demo_id,
                        inference_duration_ms=per_row_ms,
                    )
                demo.generated_count += batch_size
                demo.successful_count += batch_size
                demo.total_inference_duration_ms += elapsed_ms
                samples = list(demo.inference_duration_samples or [])
                samples.extend([per_row_ms] * batch_size)
                if len(samples) > 1000:
                    samples = samples[-1000:]
                demo.inference_duration_samples = samples
                demo.last_error = None
                session.commit()
            except Exception:
                session.rollback()
                demo = session.get(DemoSession, demo_id)
                if demo is not None:
                    demo.generated_count += batch_size
                    demo.failed_count += batch_size
                    demo.last_error = "Persistence batch failed."
                    session.commit()
