import runpy

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import text

from app.alert_desk.test_workspace import fixture_database
from app.core.db.models import Base

NAMES = {
    "alert_desk_login_tokens",
    "alert_desk_participant_sessions",
    "alert_desk_participant_passkeys",
    "alert_desk_login_throttles",
    "alert_desk_auth_events",
}


def test_participant_auth_migration_preserves_existing_data_and_retains_evidence(
    tmp_path,
):
    engine, _ = fixture_database(tmp_path / "migration.db")
    try:
        with engine.begin() as c:
            for name in NAMES:
                Base.metadata.tables[name].drop(c)
            migration = runpy.run_path("alembic/versions/0057_participant_login.py")
            context = MigrationContext.configure(
                c,
                opts={
                    "include_object": lambda obj, name, kind, reflected, compare_to: (
                        kind != "table" or name in NAMES
                    )
                },
            )
            migration["upgrade"].__globals__["op"] = Operations(context)
            migration["upgrade"]()
            policy = runpy.run_path("alembic/versions/0059_passkey_onboarding.py")
            policy["upgrade"].__globals__["op"] = Operations(context)
            policy["upgrade"]()
            assert compare_metadata(context, Base.metadata) == []
            c.execute(
                text(
                    "INSERT INTO alert_desk_auth_events (occurred_at,kind,data) VALUES ('2026-11-27','Test','{}')"
                )
            )
            with pytest.raises(
                RuntimeError, match="Retain participant authentication evidence"
            ):
                migration["downgrade"]()
            assert c.scalar(text("SELECT COUNT(*) FROM alert_desk_auth_events")) == 1
    finally:
        engine.dispose()


def test_onboarding_upgrade_invalidates_old_proofs_but_preserves_credentials(tmp_path):
    from sqlalchemy import select

    from app.alert_desk.test_workspace import create_workspace
    from app.domain.investigations import pilot
    from app.domain.models import AlertDeskAccess, AlertDeskParticipantPasskey

    engine, factory = fixture_database(tmp_path / "policy.db")
    create_workspace(factory)
    with factory.begin() as session:
        grant = session.scalar(select(AlertDeskAccess))
        session.add(
            AlertDeskParticipantPasskey(
                id="a" * 64,
                access_id=grant.id,
                binding="b" * 64,
                credential_id="c",
                public_key="d",
                sign_count=3,
                created_at=pilot.now(),
            )
        )
    try:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE alert_desk_participant_sessions DROP COLUMN purpose")
            )
            migration = runpy.run_path("alembic/versions/0059_passkey_onboarding.py")
            migration["upgrade"].__globals__["op"] = Operations(
                MigrationContext.configure(connection)
            )
            migration["upgrade"]()
            assert (
                connection.scalar(
                    text("SELECT COUNT(*) FROM alert_desk_participant_passkeys")
                )
                == 1
            )
            assert (
                connection.scalar(
                    text(
                        "SELECT COUNT(*) FROM alert_desk_participant_sessions WHERE revoked_at IS NULL"
                    )
                )
                == 0
            )
            assert (
                connection.scalar(
                    text(
                        "SELECT COUNT(*) FROM alert_desk_access WHERE session_hash IS NOT NULL"
                    )
                )
                == 0
            )
            assert (
                connection.scalar(
                    text(
                        "SELECT COUNT(*) FROM alert_desk_auth_events WHERE kind='Passkey policy activated'"
                    )
                )
                == 1
            )
            with pytest.raises(RuntimeError, match="explicit recovery plan"):
                migration["downgrade"]()
    finally:
        engine.dispose()
