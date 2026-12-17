"""Add Phase 21 demo session isolation.

Revision ID: 0002_phase21_demo_sessions
Revises: 0001_initial_phase18
Create Date: 2026-12-13
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_phase21_demo_sessions"
down_revision = "0001_initial_phase18"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())

    if "demo_sessions" not in table_names:
        op.create_table(
            "demo_sessions",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("status", sa.String(32), nullable=False),
            sa.Column("transactions_per_minute", sa.Integer(), nullable=False),
            sa.Column("batch_size", sa.Integer(), nullable=False),
            sa.Column("generated_count", sa.Integer(), nullable=False),
            sa.Column("successful_count", sa.Integer(), nullable=False),
            sa.Column("failed_count", sa.Integer(), nullable=False),
            sa.Column("total_inference_duration_ms", sa.Float(), nullable=False),
            sa.Column("inference_duration_samples", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("paused_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("stopped_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("last_error", sa.Text(), nullable=True),
        )

    demo_indexes = {
        index["name"] for index in inspector.get_indexes("demo_sessions")
    }
    if "ix_demo_sessions_status" not in demo_indexes:
        op.create_index("ix_demo_sessions_status", "demo_sessions", ["status"])
    if "ix_demo_sessions_created_at" not in demo_indexes:
        op.create_index("ix_demo_sessions_created_at", "demo_sessions", ["created_at"])

    transaction_columns = {
        column["name"] for column in inspector.get_columns("transactions")
    }
    if "demo_session_id" not in transaction_columns:
        op.add_column(
            "transactions",
            sa.Column(
                "demo_session_id",
                sa.String(36),
                nullable=True,
            ),
        )

    transaction_foreign_keys = {
        tuple(foreign_key.get("constrained_columns", []))
        for foreign_key in sa.inspect(op.get_bind()).get_foreign_keys("transactions")
    }
    if ("demo_session_id",) not in transaction_foreign_keys:
        with op.batch_alter_table("transactions") as batch_op:
            batch_op.create_foreign_key(
                "fk_transactions_demo_session_id",
                "demo_sessions",
                ["demo_session_id"],
                ["id"],
                ondelete="RESTRICT",
            )

    prediction_columns = {
        column["name"] for column in inspector.get_columns("predictions")
    }
    if "demo_session_id" not in prediction_columns:
        op.add_column(
            "predictions",
            sa.Column(
                "demo_session_id",
                sa.String(36),
                nullable=True,
            ),
        )


    prediction_foreign_keys = {
        tuple(foreign_key.get("constrained_columns", []))
        for foreign_key in sa.inspect(op.get_bind()).get_foreign_keys("predictions")
    }
    if ("demo_session_id",) not in prediction_foreign_keys:
        with op.batch_alter_table("predictions") as batch_op:
            batch_op.create_foreign_key(
                "fk_predictions_demo_session_id",
                "demo_sessions",
                ["demo_session_id"],
                ["id"],
                ondelete="RESTRICT",
            )


def downgrade() -> None:
    op.drop_column("predictions", "demo_session_id")
    op.drop_column("transactions", "demo_session_id")
    op.drop_table("demo_sessions")
