"""Create Phase 18 database tables.

Revision ID: 0001_initial_phase18
Revises:
Create Date: 2026-12-13
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_phase18"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "model_versions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("model_version", sa.String(128), nullable=False),
        sa.Column("model_name", sa.String(128), nullable=False),
        sa.Column("model_family", sa.String(128), nullable=False),
        sa.Column("calibration_method", sa.String(64), nullable=False),
        sa.Column("artifact_sha256", sa.String(64), nullable=False),
        sa.Column("metadata_sha256", sa.String(64), nullable=True),
        sa.Column("registered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.UniqueConstraint("model_version", name="uq_model_versions_model_version"),
    )
    op.create_index("ix_model_versions_status", "model_versions", ["status"])

    op.create_table(
        "transactions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("transaction_reference", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("transaction_time", sa.Float(), nullable=True),
        sa.Column("amount", sa.Float(), nullable=True),
        sa.Column("feature_payload", sa.JSON(), nullable=True),
        sa.Column("source", sa.String(32), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.UniqueConstraint("transaction_reference", name="uq_transactions_reference"),
    )
    op.create_index("ix_transactions_created_at", "transactions", ["created_at"])
    op.create_index("ix_transactions_source", "transactions", ["source"])

    op.create_table(
        "predictions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("transaction_id", sa.String(36), sa.ForeignKey("transactions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("model_version_id", sa.String(36), sa.ForeignKey("model_versions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("fraud_probability", sa.Float(), nullable=False),
        sa.Column("risk_percentage", sa.Float(), nullable=False),
        sa.Column("decision_status", sa.String(64), nullable=False),
        sa.Column("threshold_status", sa.String(64), nullable=False),
        sa.Column("inference_duration_ms", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_predictions_created_at", "predictions", ["created_at"])
    op.create_index("ix_predictions_decision_status", "predictions", ["decision_status"])
    op.create_index("ix_predictions_model_version_id", "predictions", ["model_version_id"])

    op.create_table(
        "fraud_alerts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("transaction_id", sa.String(36), sa.ForeignKey("transactions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("prediction_id", sa.String(36), sa.ForeignKey("predictions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("alert_status", sa.String(32), nullable=False),
        sa.Column("review_status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reviewer_reference", sa.String(128), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
        sa.UniqueConstraint("prediction_id", name="uq_fraud_alerts_prediction"),
    )
    op.create_index("ix_fraud_alerts_review_status", "fraud_alerts", ["review_status"])
    op.create_index("ix_fraud_alerts_created_at", "fraud_alerts", ["created_at"])

    op.create_table(
        "prediction_audit_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("entity_type", sa.String(64), nullable=False),
        sa.Column("entity_id", sa.String(36), nullable=False),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actor_type", sa.String(64), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
    )
    op.create_index("ix_prediction_audit_logs_entity", "prediction_audit_logs", ["entity_type", "entity_id"])
    op.create_index("ix_prediction_audit_logs_timestamp", "prediction_audit_logs", ["timestamp"])


def downgrade() -> None:
    op.drop_table("prediction_audit_logs")
    op.drop_table("fraud_alerts")
    op.drop_table("predictions")
    op.drop_table("transactions")
    op.drop_table("model_versions")
