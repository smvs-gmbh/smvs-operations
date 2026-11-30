"""Join targeted PROD authentication with the DEV/TEST Hub branch."""
revision = "0064_merge_production_passkey"
down_revision = ("0062_merge_manual_declarations", "0063_merge_passkey_manual")
branch_labels = depends_on = None

def upgrade():
    pass

def downgrade():
    pass
