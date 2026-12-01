import runpy

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


def test_targeted_upgrade_is_idempotent_and_preserves_settings_and_progress():
    engine = create_engine("sqlite://")
    with engine.begin() as c:
        c.execute(
            text(
                "CREATE TABLE intelligence_rule_revisions (id INTEGER PRIMARY KEY,source_namespace TEXT,version INTEGER,operation TEXT,market TEXT,created_at DATETIME)"
            )
        )
        c.execute(
            text(
                "INSERT INTO intelligence_rule_revisions VALUES (1,'source',2,'EXPORTED','CH','2026-12-01')"
            )
        )
        op = Operations(MigrationContext.configure(c))
        migrations = []
        for name in ["0065_prod_automatic_a7", "0065_prod_automatic_a7"]:
            migration = runpy.run_path("alembic/versions/" + name + ".py")
            migration["upgrade"].__globals__["op"] = op
            migration["upgrade"]()
            migrations.append(migration)
        assert c.execute(
            text(
                "SELECT operation,market,automatic_config FROM intelligence_rule_revisions"
            )
        ).one() == ("EXPORTED", "CH", None)
        c.execute(text("UPDATE intelligence_rule_revisions SET automatic_config='{}'"))
        c.execute(
            text(
                "INSERT INTO intelligence_rule_progress VALUES ('source',2,42,100,50,NULL)"
            )
        )
        for migration in migrations:
            migration["upgrade"]()
        assert c.execute(
            text("SELECT cursor_id,completions FROM intelligence_rule_progress")
        ).one() == (42, 50)
        for migration in migrations:
            migration["downgrade"].__globals__["op"] = op
            with pytest.raises(RuntimeError, match="Retain automatic rule"):
                migration["downgrade"]()
        assert inspect(c).has_table("intelligence_rule_progress")
    engine.dispose()
