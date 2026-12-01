"""Separate current EMVO OBP reference snapshots and short-lived import previews."""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from alembic import op

revision = "0069_prod_obp_reports"
down_revision = "0067_prod_exception_rules"
branch_labels = depends_on = None


def upgrade():
    op.create_table(
        "obp_report_snapshots",
        sa.Column("kind", sa.String(20), primary_key=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("report_month", sa.Date(), nullable=False),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column(
            "source_bytes",
            sa.LargeBinary().with_variant(mysql.MEDIUMBLOB(), "mysql"),
            nullable=False,
        ),
        sa.Column("data", sa.JSON(), nullable=False),
        sa.Column("imported_at", sa.DateTime(), nullable=False),
        sa.Column("imported_by", sa.String(100), nullable=False),
    )
    op.create_table(
        "obp_report_drafts",
        sa.Column("token_hash", sa.String(64), primary_key=True),
        sa.Column("actor", sa.String(100), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
    )
    op.create_index(
        "ix_obp_report_drafts_expires_at", "obp_report_drafts", ["expires_at"]
    )
    op.create_table(
        "obp_report_receipts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("occurred_at", sa.DateTime(), nullable=False),
        sa.Column("actor", sa.String(100), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
    )
    op.get_bind().execute(
        sa.text("INSERT INTO import_mutexes (import_key) VALUES (:key)"),
        {"key": "reference:obp_reports"},
    )


def downgrade():
    if (
        op.get_bind()
        .execute(sa.text("SELECT COUNT(*) FROM obp_report_snapshots"))
        .scalar_one()
        or op.get_bind()
        .execute(sa.text("SELECT COUNT(*) FROM obp_report_receipts"))
        .scalar_one()
    ):
        raise RuntimeError(
            "Retained OBP report evidence exists; use forward repair or an approved archival procedure."
        )
    op.drop_table("obp_report_receipts")
    op.drop_index("ix_obp_report_drafts_expires_at", table_name="obp_report_drafts")
    op.drop_table("obp_report_drafts")
    op.drop_table("obp_report_snapshots")
    op.get_bind().execute(
        sa.text("DELETE FROM import_mutexes WHERE import_key=:key"),
        {"key": "reference:obp_reports"},
    )
