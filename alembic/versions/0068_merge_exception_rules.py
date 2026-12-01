"""Reconcile DEV/TEST and targeted PROD exception-rule schemas."""

revision = "0068_merge_exception_rules"
down_revision = ("0067_exception_rules", "0067_prod_exception_rules")
branch_labels = depends_on = None


def upgrade():
    pass


def downgrade():
    pass
