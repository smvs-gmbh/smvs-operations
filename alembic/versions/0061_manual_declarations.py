"""Retain manual declaration provenance and explicit fee-calculation snapshots."""

import sqlalchemy as sa
from alembic import op

revision = "0061_manual_declarations"
down_revision = "0060_hub_closure"
branch_labels = depends_on = None


def upgrade():
    op.add_column("crm_self_declarations", sa.Column("local_data", sa.JSON(), nullable=True))
    op.add_column("crm_self_declarations", sa.Column("version", sa.Integer(), nullable=False, server_default="1"))


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT COUNT(*) FROM crm_self_declarations WHERE local_data IS NOT NULL")):
        raise RuntimeError("Retain manual declarations and fee-calculation history before downgrading.")
    op.drop_column("crm_self_declarations", "version")
    op.drop_column("crm_self_declarations", "local_data")
