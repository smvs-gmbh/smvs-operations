"""Retain manual declaration provenance and explicit fee-calculation snapshots."""

import sqlalchemy as sa
from alembic import op

revision = "0058_manual_declarations"
down_revision = "0058_alert_desk_attachments"
branch_labels = ("production_manual_declarations",)
depends_on = None


def upgrade():
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("crm_self_declarations")}
    if "local_data" not in columns:
        op.add_column("crm_self_declarations", sa.Column("local_data", sa.JSON(), nullable=True))
    if "version" not in columns:
        op.add_column("crm_self_declarations", sa.Column("version", sa.Integer(), nullable=False, server_default="1"))


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT COUNT(*) FROM crm_self_declarations WHERE local_data IS NOT NULL")):
        raise RuntimeError("Retain manual declarations and fee-calculation history before downgrading.")
    op.drop_column("crm_self_declarations", "version")
    op.drop_column("crm_self_declarations", "local_data")
