"""Add authenticated user accounts.

Revision ID: 0003_user_accounts
Revises: 0002_phase21_demo_sessions
"""
from alembic import op
import sqlalchemy as sa
revision = "0003_user_accounts"
down_revision = "0002_phase21_demo_sessions"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("password_hash", sa.String(256), nullable=False),
        sa.Column("role", sa.String(32), nullable=False, server_default="ANALYST"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
def downgrade():
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
