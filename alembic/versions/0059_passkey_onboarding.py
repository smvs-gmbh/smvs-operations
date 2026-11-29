"""Separate setup-only access and invalidate all pre-policy sessions/email links."""

import sqlalchemy as sa

from alembic import op

revision = "0059_passkey_onboarding"
down_revision = "0058_alert_desk_attachments"
branch_labels = depends_on = None


def upgrade():
    connection = op.get_bind()
    affected = connection.scalar(sa.text("SELECT COUNT(*) FROM alert_desk_access"))
    if affected:
        audit = sa.table(
            "alert_desk_auth_events",
            sa.column("occurred_at", sa.DateTime()),
            sa.column("kind", sa.String()),
            sa.column("data", sa.JSON()),
        )
        connection.execute(
            audit.insert().values(
                occurred_at=sa.func.current_timestamp(),
                kind="Passkey policy activated",
                data={
                    "migration": revision,
                    "affected_access_grants": affected,
                    "old_sessions_invalidated": True,
                    "passkeys_preserved": True,
                },
            )
        )
    op.add_column(
        "alert_desk_participant_sessions",
        sa.Column("purpose", sa.String(12), nullable=False, server_default="legacy"),
    )
    # Fail closed: old mailbox sessions must not survive the new authentication policy.
    op.execute(
        "UPDATE alert_desk_participant_sessions SET revoked_at = CURRENT_TIMESTAMP WHERE revoked_at IS NULL"
    )
    op.execute(
        "UPDATE alert_desk_access SET session_hash = NULL, session_expires_at = NULL"
    )
    op.execute("DELETE FROM alert_desk_login_tokens")
    op.execute("UPDATE alert_desk_grants SET invite_hash = NULL, session_hash = NULL")


def downgrade():
    connection = op.get_bind()
    if connection.scalar(
        sa.text("SELECT COUNT(*) FROM alert_desk_access")
    ) or connection.scalar(sa.text("SELECT COUNT(*) FROM alert_desk_auth_events")):
        raise RuntimeError(
            "Authentication policy rollback requires an explicit recovery plan; do not restore email access."
        )
    # Empty-schema reversal is safe for migration qualification only.
    op.drop_column("alert_desk_participant_sessions", "purpose")
