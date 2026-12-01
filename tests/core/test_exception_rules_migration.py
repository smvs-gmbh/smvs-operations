import json
import runpy

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


def test_migrate_legacy_settings_without_rewriting_evidence_or_reactivating_corrupt_policy():
    engine = create_engine("sqlite://")
    with engine.begin() as c:
        c.execute(
            text(
                "CREATE TABLE intelligence_rule_revisions (id INTEGER PRIMARY KEY, source_namespace TEXT,version INTEGER,automatic_config JSON)"
            )
        )
        valid = {
            "enabled": True,
            "operations": ["EXPORTED"],
            "markets": ["CH"],
            "operation_codes": ["51320401"],
            "max_minutes": 30,
            "require_audit": True,
            "actor": "Portal user 7",
            "reason": "Approved original legacy policy",
        }
        corrupt = {**valid, "actor": ""}
        for identifier, ns, config in [
            (1, "source", valid),
            (2, "corrupt", corrupt),
            (3, "empty", None),
        ]:
            c.execute(
                text(
                    "INSERT INTO intelligence_rule_revisions VALUES (:id,:ns,1,:config)"
                ),
                {
                    "id": identifier,
                    "ns": ns,
                    "config": json.dumps(config) if config is not None else None,
                },
            )
        before = c.execute(text("SELECT * FROM intelligence_rule_revisions")).all()
        module = runpy.run_path("alembic/versions/0067_exception_rule_configurator.py")
        module["upgrade"].__globals__["op"] = Operations(MigrationContext.configure(c))
        module["upgrade"]()
        assert (
            before == c.execute(text("SELECT * FROM intelligence_rule_revisions")).all()
        )
        rows = c.execute(
            text(
                "SELECT source_namespace,enabled,configuration FROM exception_rules ORDER BY id"
            )
        ).all()
        assert len(rows) == 2 and rows[0].enabled == 1 and rows[1].enabled == 0
        config = json.loads(rows[0].configuration)
        assert (
            config["action"] == "complete_a7_repeat" and config["require_audit"] is True
        )
        assert {
            "field": "operationCode",
            "operator": "in",
            "value": ["51320401"],
        } in config["conditions"]["all"]
        assert c.scalar(text("SELECT COUNT(*) FROM exception_rule_revisions")) == 2
        second = runpy.run_path("alembic/versions/0067_prod_exception_rules.py")
        second["upgrade"].__globals__["op"] = Operations(MigrationContext.configure(c))
        second["upgrade"]()
        module["upgrade"]()
        assert c.scalar(text("SELECT COUNT(*) FROM exception_rule_revisions")) == 2
        module["downgrade"].__globals__["op"] = Operations(
            MigrationContext.configure(c)
        )
        with pytest.raises(RuntimeError, match="Retain exception rule"):
            module["downgrade"]()
        assert inspect(c).has_table("exception_rules")
    engine.dispose()
