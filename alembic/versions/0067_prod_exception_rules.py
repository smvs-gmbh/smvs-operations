"""Generic exception rules; retain legacy configuration/history and migrate ownership."""

import json
import re
from datetime import UTC, datetime

import sqlalchemy as sa

from alembic import op

revision = "0067_prod_exception_rules"
down_revision = "0065_prod_automatic_a7"
branch_labels = depends_on = None


def legacy_config(raw):
    """Frozen conversion: generic predicates narrow the same fixed A7 evidence profile."""
    if not isinstance(raw, dict):
        raise TypeError("Invalid legacy policy")
    operations = raw.get("operations", ["EXPORTED", "DESTROYED"])
    if (
        not isinstance(operations, list)
        or not operations
        or not set(operations) <= {"EXPORTED", "DESTROYED"}
    ):
        raise ValueError("Invalid legacy operations")
    nodes = [
        {"field": "errorCode", "operator": "equals", "value": "A7"},
        {"field": "attemptedOperation", "operator": "in", "value": operations},
        {
            "field": "sourceLocationID",
            "operator": "field_equals",
            "other_field": "packLastUpdateLocationID",
        },
        {
            "field": "sourceMarket",
            "operator": "field_equals",
            "other_field": "packLastUpdateMarket",
        },
        {"field": "pluIntervalMinutes", "operator": "greater_than", "value": "0"},
    ]
    for field, key in [
        ("sourceMarket", "markets"),
        ("operationCode", "operation_codes"),
    ]:
        values = raw.get(key, [])
        if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
            raise ValueError("Invalid legacy filter")
        if values:
            nodes.append({"field": field, "operator": "in", "value": values})
    minutes = raw.get("max_minutes")
    if minutes is not None:
        if type(minutes) is not int or not 1 <= minutes <= 52_560_000:
            raise ValueError("Invalid legacy interval")
        nodes.append(
            {
                "field": "pluIntervalMinutes",
                "operator": "at_most",
                "value": str(minutes),
            }
        )
    if (
        type(raw.get("require_audit", False)) is not bool
        or type(raw.get("enabled", False)) is not bool
    ):
        raise ValueError("Invalid legacy activation")
    return {
        "conditions": {"all": nodes},
        "action": "complete_a7_repeat",
        "require_audit": raw.get("require_audit", False),
    }


def upgrade():
    connection = op.get_bind()
    existing = sa.inspect(connection)
    if existing.has_table("exception_rules") and existing.has_table(
        "exception_rule_revisions"
    ):
        # Reconcile the identical targeted PROD branch without rewriting versions.
        missing = connection.scalar(
            sa.text(
                "SELECT COUNT(*) FROM intelligence_rule_revisions r WHERE r.automatic_config IS NOT NULL AND r.version=(SELECT MAX(s.version) FROM intelligence_rule_revisions s WHERE s.source_namespace=r.source_namespace) AND NOT EXISTS (SELECT 1 FROM exception_rules g WHERE g.source_namespace=r.source_namespace AND g.legacy_key='A7-repeat-operation')"
            )
        )
        if missing:
            raise RuntimeError(
                "Incomplete legacy rule transfer; retain evidence and use forward repair."
            )
        return
    if existing.has_table("exception_rules") or existing.has_table(
        "exception_rule_revisions"
    ):
        raise RuntimeError("Incomplete exception-rule schema; use forward repair.")
    op.create_table(
        "exception_rules",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source_namespace", sa.String(255), nullable=False),
        sa.Column("legacy_key", sa.String(80), nullable=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("configuration", sa.JSON(), nullable=False),
        sa.Column("cursor_id", sa.Integer(), nullable=False),
        sa.Column("evaluations", sa.BigInteger(), nullable=False),
        sa.Column("actions", sa.BigInteger(), nullable=False),
        sa.Column("last_tick_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint(
            "source_namespace", "legacy_key", name="uq_exception_rule_legacy"
        ),
    )
    op.create_index(
        "ix_exception_rules_source_namespace", "exception_rules", ["source_namespace"]
    )
    op.create_table(
        "exception_rule_revisions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "rule_id", sa.Integer(), sa.ForeignKey("exception_rules.id"), nullable=False
        ),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("configuration", sa.JSON(), nullable=False),
        sa.Column("actor", sa.String(100), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("rule_id", "version", name="uq_exception_rule_version"),
    )
    op.create_index(
        "ix_exception_rule_revisions_rule_id", "exception_rule_revisions", ["rule_id"]
    )
    c = op.get_bind()
    metadata = sa.MetaData()
    rules = sa.Table("exception_rules", metadata, autoload_with=c)
    revisions = sa.Table("exception_rule_revisions", metadata, autoload_with=c)
    rows = c.execute(
        sa.text(
            "SELECT r.id,r.source_namespace,r.automatic_config FROM intelligence_rule_revisions r WHERE r.version=(SELECT MAX(s.version) FROM intelligence_rule_revisions s WHERE s.source_namespace=r.source_namespace)"
        )
    ).mappings()
    for row in rows:
        raw = row["automatic_config"]
        if raw is None:
            continue
        try:
            raw = json.loads(raw) if isinstance(raw, str) else raw
            config = legacy_config(raw)
            enabled = raw.get("enabled", False)
            if enabled and (
                not isinstance(raw.get("actor"), str)
                or not raw["actor"]
                or not isinstance(raw.get("reason"), str)
                or not 10 <= len(raw["reason"].strip()) <= 1000
                or any(not re.fullmatch(r"[A-Z]{2}", v) for v in raw.get("markets", []))
                or any(
                    not re.fullmatch(r"[0-9]{8}", v)
                    for v in raw.get("operation_codes", [])
                )
            ):
                enabled = False
        except (ValueError, TypeError, AttributeError):
            raw, config, enabled = {}, legacy_config({}), False
        result = c.execute(
            rules.insert().values(
                source_namespace=row["source_namespace"],
                legacy_key="A7-repeat-operation",
                name="A7 repeated Export / Destroy",
                version=1,
                enabled=enabled,
                configuration=config,
                cursor_id=0,
                evaluations=0,
                actions=0,
            )
        )
        c.execute(
            revisions.insert().values(
                rule_id=result.inserted_primary_key[0],
                version=1,
                name="A7 repeated Export / Destroy",
                enabled=enabled,
                configuration=config,
                actor="Migration 0067",
                reason=f"Transferred legacy revision {row['id']}; original actor, reason and decisions remain in legacy history. "
                + str(raw.get("reason", "")),
                created_at=datetime.now(UTC).replace(tzinfo=None),
            )
        )


def downgrade():
    c = op.get_bind()
    if c.scalar(sa.text("SELECT COUNT(*) FROM exception_rules")):
        raise RuntimeError(
            "Retain exception rule versions and decision evidence; use forward repair."
        )
    op.drop_table("exception_rule_revisions")
    op.drop_table("exception_rules")
