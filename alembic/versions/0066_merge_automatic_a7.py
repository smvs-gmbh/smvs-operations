"""Join the targeted PROD rule migration with the DEV/TEST line."""

revision = "0066_merge_automatic_a7"
down_revision = ("0065_automatic_a7_rule", "0065_prod_automatic_a7")
branch_labels = depends_on = None


def upgrade():
    pass


def downgrade():
    pass
