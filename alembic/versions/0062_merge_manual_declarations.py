"""Reconcile the targeted PROD manual-declaration branch with the DEV/TEST line."""
revision = "0062_merge_manual_declarations"
down_revision = ("0061_manual_declarations", "0058_manual_declarations")
branch_labels = depends_on = None


def upgrade():
    pass


def downgrade():
    pass
