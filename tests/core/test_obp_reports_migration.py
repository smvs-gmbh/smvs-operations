import runpy

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


def test_obp_migration_preserves_existing_data_and_refuses_evidence_loss():
    engine = create_engine("sqlite://")
    with engine.begin() as c:
        c.execute(
            text("CREATE TABLE import_mutexes (import_key VARCHAR(100) PRIMARY KEY)")
        )
        c.execute(text("INSERT INTO import_mutexes VALUES ('existing')"))
        migration = runpy.run_path("alembic/versions/0069_prod_obp_reports.py")
        migration["upgrade"].__globals__["op"] = Operations(
            MigrationContext.configure(c)
        )
        migration["upgrade"]()
        assert set(inspect(c).get_table_names()) == {
            "import_mutexes",
            "obp_report_snapshots",
            "obp_report_drafts",
            "obp_report_receipts",
        }
        assert (
            c.scalar(
                text("SELECT COUNT(*) FROM import_mutexes WHERE import_key='existing'")
            )
            == 1
        )
        migration["downgrade"].__globals__["op"] = Operations(
            MigrationContext.configure(c)
        )
        migration["downgrade"]()
        assert inspect(c).get_table_names() == ["import_mutexes"]
        migration["upgrade"]()
        c.execute(
            text(
                "INSERT INTO obp_report_receipts (id,occurred_at,actor,metadata_json) VALUES (1,'2026-12-01','fixture','{}')"
            )
        )
        import pytest

        with pytest.raises(RuntimeError, match="Retained OBP"):
            migration["downgrade"]()
    engine.dispose()
