"""Add P-002 intelligence tables and explainability columns

Revision ID: 0002_p002_intelligence
Revises: 0001_initial
Create Date: 2026-12-19
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0002_p002_intelligence"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)
    existing_tables = set(insp.get_table_names())

    if "health_snapshots" not in existing_tables:
        op.create_table(
            "health_snapshots",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("festival_id", sa.Integer(), sa.ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False),
            sa.Column("overall_score", sa.Integer(), nullable=False),
            sa.Column("categories_json", sa.Text(), nullable=False, server_default="{}"),
            sa.Column("schedule_version", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("trigger", sa.String(length=120), nullable=False, server_default="system"),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )

    if "agent_runs" in existing_tables:
        cols = {c["name"] for c in insp.get_columns("agent_runs")}
        if "explainability_json" not in cols:
            op.add_column(
                "agent_runs",
                sa.Column("explainability_json", sa.Text(), nullable=False, server_default="{}"),
            )


def downgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)
    existing_tables = set(insp.get_table_names())
    if "health_snapshots" in existing_tables:
        op.drop_table("health_snapshots")
