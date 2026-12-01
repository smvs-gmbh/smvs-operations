"""Versioned automatic local A7 completion and bounded worker progress."""

import sqlalchemy as sa

from alembic import op

revision = "0065_automatic_a7_rule"
down_revision = "0064_merge_production_passkey"
branch_labels = depends_on = None


def upgrade():
    connection = op.get_bind()
    if "automatic_config" not in {
        column["name"]
        for column in sa.inspect(connection).get_columns("intelligence_rule_revisions")
    }:
        op.add_column(
            "intelligence_rule_revisions",
            sa.Column("automatic_config", sa.JSON(), nullable=True),
        )
    if sa.inspect(connection).has_table("intelligence_rule_progress"):
        return
    op.create_table(
        "intelligence_rule_progress",
        sa.Column("source_namespace", sa.String(255), primary_key=True),
        sa.Column("rule_version", sa.Integer(), nullable=False),
        sa.Column("cursor_id", sa.Integer(), nullable=False),
        sa.Column("evaluations", sa.BigInteger(), nullable=False),
        sa.Column("completions", sa.BigInteger(), nullable=False),
        sa.Column("last_tick_at", sa.DateTime(), nullable=True),
    )


def downgrade():
    connection = op.get_bind()
    columns = {
        column["name"]
        for column in sa.inspect(connection).get_columns("intelligence_rule_revisions")
    }
    if "automatic_config" in columns and connection.scalar(
        sa.text(
            "SELECT COUNT(*) FROM intelligence_rule_revisions WHERE automatic_config IS NOT NULL"
        )
    ):
        raise RuntimeError(
            "Retain automatic rule configuration and decision evidence; use forward repair."
        )
    if sa.inspect(connection).has_table("intelligence_rule_progress"):
        op.drop_table("intelligence_rule_progress")
    if "automatic_config" in columns:
        op.drop_column("intelligence_rule_revisions", "automatic_config")
