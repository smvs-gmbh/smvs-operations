"""Audited, opt-in Hub closure reconciliation with retained observations."""

import sqlalchemy as sa

from alembic import op

revision = "0060_hub_closure"
down_revision = "0059_passkey_onboarding"
branch_labels = depends_on = None


def upgrade():
    op.add_column(
        "alert_desk_settings",
        sa.Column(
            "hub_close_enabled", sa.Boolean(), nullable=False, server_default="0"
        ),
    )
    op.add_column(
        "alert_desk_settings",
        sa.Column(
            "hub_poll_seconds", sa.Integer(), nullable=False, server_default="300"
        ),
    )
    op.add_column(
        "alert_desk_settings",
        sa.Column(
            "hub_policy_version", sa.Integer(), nullable=False, server_default="0"
        ),
    )
    op.add_column("alert_desk_settings", sa.Column("hub_lease_until", sa.DateTime()))
    op.create_table(
        "ams_hub_observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("exception_id", sa.Integer(), sa.ForeignKey("nmvs_exceptions.id")),
        sa.Column("checked_at", sa.DateTime(), nullable=False),
        sa.Column("source_version", sa.String(64), nullable=False),
        sa.Column("environment", sa.String(12), nullable=False),
        sa.Column("state", sa.String(20), nullable=False),
        sa.Column("data", sa.JSON(), nullable=False),
    )
    op.create_index(
        "ix_ams_hub_observations_exception_id", "ams_hub_observations", ["exception_id"]
    )
    op.create_index(
        "ix_ams_hub_observations_checked_at", "ams_hub_observations", ["checked_at"]
    )


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT COUNT(*) FROM ams_hub_observations")):
        raise RuntimeError("Retain Hub evidence before downgrading.")
    op.drop_table("ams_hub_observations")
    for column in (
        "hub_lease_until",
        "hub_policy_version",
        "hub_poll_seconds",
        "hub_close_enabled",
    ):
        op.drop_column("alert_desk_settings", column)
