"""Typed, bounded predicates over retained exception evidence; no executable expressions."""

from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation

TEXT_FIELDS = [
    "clientID",
    "errorCode",
    "userAgent",
    "apiVersion",
    "productCode",
    "errorMessage",
    "eventMessage",
    "serialNumber",
    "sourceMarket",
    "operationCode",
    "transactionID",
    "uniqueAlertID",
    "organisationID",
    "currentPackState",
    "sourceLocationID",
    "productCodeScheme",
    "providedBatchNumber",
    "packLastUpdateMarket",
    "sourceBusinessProcess",
    "packLastUpdateLocationID",
    "requestedPackTargetState",
    "attemptedOperation",
]
FIELDS = {name: "text" for name in TEXT_FIELDS} | {
    "verifiedRepeatEvidence": "boolean",
    "manualEntry": "boolean",
    "isIntermarket": "boolean",
    "alertDateTime": "timestamp",
    "packLastUpdateTimestamp": "timestamp",
    "providedExpiryDate": "expiry",
    "alertRecencyValue": "number",
    "numberOfDispenseAttempts": "number",
    "pluIntervalMinutes": "interval",
}
MAPPED = {
    "errorCode": "error_code",
    "productCode": "product_code",
    "serialNumber": "serial_number",
    "sourceMarket": "source_market",
    "transactionID": "transaction_id",
    "uniqueAlertID": "unique_alert_id",
    "organisationID": "organisation_id",
    "sourceLocationID": "source_location_id",
    "productCodeScheme": "product_code_scheme",
    "providedBatchNumber": "provided_batch",
    "sourceBusinessProcess": "business_process",
    "packLastUpdateLocationID": "last_update_location_id",
}
OPERATORS = {
    "text": (
        "equals",
        "not_equals",
        "in",
        "contains",
        "field_equals",
        "field_not_equals",
        "missing",
        "present",
    ),
    "boolean": ("equals", "missing", "present"),
    "number": (
        "equals",
        "not_equals",
        "less_than",
        "at_most",
        "greater_than",
        "at_least",
        "field_equals",
        "missing",
        "present",
    ),
    "timestamp": (
        "equals",
        "less_than",
        "at_most",
        "greater_than",
        "at_least",
        "field_equals",
        "missing",
        "present",
    ),
    "expiry": (
        "equals",
        "less_than",
        "at_most",
        "greater_than",
        "at_least",
        "missing",
        "present",
    ),
    "interval": (
        "equals",
        "less_than",
        "at_most",
        "greater_than",
        "at_least",
        "missing",
        "present",
    ),
}
MAX_CONDITIONS = 30


def convert(value, kind):
    if value is None or value == "":
        raise ValueError("Missing value.")
    if kind == "text":
        if not isinstance(value, str) or len(value) > 10000:
            raise ValueError("Use a text value.")
        return value
    if kind == "boolean":
        if type(value) is not bool:
            raise ValueError("Choose true or false.")
        return value
    if kind in {"number", "interval"}:
        if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
            raise ValueError("Use a finite number.")
        try:
            number = Decimal(str(value))
            if not number.is_finite() or len(str(value)) > 80:
                raise ValueError("Use a finite number.")
            return number
        except InvalidOperation:
            raise ValueError("Use a finite number.") from None
    if not isinstance(value, str):
        raise TypeError("Use an unambiguous date or timestamp.")
    if kind == "timestamp":
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError("Include a timestamp timezone.")
        return parsed.astimezone(UTC)
    if kind == "expiry":
        # Preserve the original YYMMDD; invalid/ambiguous calendar dates do not match.
        if len(value) == 6 and value.isascii() and value.isdigit():
            return date(2000 + int(value[:2]), int(value[2:4]), int(value[4:]))
        return date.fromisoformat(value)
    raise ValueError("Unsupported field type.")


def validate(tree):
    count = [0]

    def visit(node, depth):
        count[0] += 1
        if count[0] > 45 or depth > 3 or not isinstance(node, dict):
            raise ValueError("Use up to 30 conditions and three nested groups.")
        if "all" in node or "any" in node:
            if len(node) != 1:
                raise ValueError("Choose all or any for each group.")
            key = "all" if "all" in node else "any"
            children = node[key]
            if (
                not isinstance(children, list)
                or not 1 <= len(children) <= MAX_CONDITIONS
            ):
                raise ValueError("Every group needs at least one condition.")
            return {key: [visit(child, depth + 1) for child in children]}
        field, operator = node.get("field"), node.get("operator")
        if field not in FIELDS or operator not in OPERATORS[FIELDS[field]]:
            raise ValueError("Choose a supported field and operator.")
        if set(node) - {"field", "operator", "value", "other_field"}:
            raise ValueError("Unsupported condition property.")
        result = {"field": field, "operator": operator}
        if operator.startswith("field_"):
            other = node.get("other_field")
            if other not in FIELDS or FIELDS[other] != FIELDS[field] or other == field:
                raise ValueError("Compare two different fields of the same type.")
            result["other_field"] = other
        elif operator not in {"missing", "present"}:
            value = node.get("value")
            if operator == "in":
                if not isinstance(value, list) or not 1 <= len(value) <= 50:
                    raise ValueError("Provide one to fifty comparison values.")
                for item in value:
                    convert(item, FIELDS[field])
            else:
                convert(value, FIELDS[field])
            result["value"] = value
        return result

    result = visit(tree, 0)
    if leaf_count(result) > MAX_CONDITIONS:
        raise ValueError("Use up to 30 conditions.")
    return result


def leaf_count(tree):
    key = "all" if "all" in tree else "any" if "any" in tree else None
    return sum(leaf_count(n) for n in tree[key]) if key else 1


def raw_value(record, field):
    if field == "verifiedRepeatEvidence":
        from app.domain.exceptions.automatic_repeat import (
            Policy,
        )
        from app.domain.exceptions.automatic_repeat import (
            evaluate as repeat_evaluate,
        )

        return bool(repeat_evaluate(record, Policy())[0])
    raw = record.evidence or {}
    if field == "pluIntervalMinutes":
        later = convert(raw_value(record, "alertDateTime"), "timestamp")
        earlier = convert(raw_value(record, "packLastUpdateTimestamp"), "timestamp")
        delta = later - earlier
        microseconds = (
            delta.days * 86400 + delta.seconds
        ) * 1_000_000 + delta.microseconds
        return Decimal(microseconds) / 60_000_000
    if field in raw:
        value = raw[field]
        return str(value) if field == "organisationID" and type(value) is int else value
    if field == "alertDateTime":
        value = record.alert_at
        if value:
            return (
                value.replace(tzinfo=UTC) if value.tzinfo is None else value
            ).isoformat()
    if field == "isIntermarket":
        value = getattr(record, "is_intermarket", None)
        return bool(value) if value in (0, 1) else None
    return retained_value(record, field)


def retained_value(record, field):
    value = getattr(record, MAPPED.get(field, ""), None)
    return str(value) if field == "organisationID" and value is not None else value


def evaluate(record, tree):
    """Return outcome and every leaf explanation, including missing/invalid evidence."""
    explanations = []

    def visit(node):
        for key in ("all", "any"):
            if key in node:
                outcomes = [visit(child) for child in node[key]]
                return all(outcomes) if key == "all" else any(outcomes)
        field, operator = node["field"], node["operator"]
        value = None
        comparison_value = None
        try:
            value = raw_value(record, field)
            if operator == "missing":
                outcome = value is None or value == ""
            elif operator == "present":
                convert(value, FIELDS[field])
                outcome = True
            else:
                actual = convert(value, FIELDS[field])
                if operator.startswith("field_"):
                    comparison_value = raw_value(record, node["other_field"])
                    expected = convert(
                        raw_value(record, node["other_field"]), FIELDS[field]
                    )
                elif operator == "in":
                    expected = [convert(v, FIELDS[field]) for v in node["value"]]
                else:
                    expected = convert(node["value"], FIELDS[field])
                outcome = {
                    "equals": lambda: actual == expected,
                    "not_equals": lambda: actual != expected,
                    "field_equals": lambda: actual == expected,
                    "field_not_equals": lambda: actual != expected,
                    "in": lambda: actual in expected,
                    "contains": lambda: expected in actual,
                    "less_than": lambda: actual < expected,
                    "at_most": lambda: actual <= expected,
                    "greater_than": lambda: actual > expected,
                    "at_least": lambda: actual >= expected,
                }[operator]()
            note = "Matches." if outcome else "Does not match."
        except (ValueError, TypeError, AttributeError, OverflowError):
            outcome, note = False, "Missing, invalid or ambiguous evidence."
        explanations.append(
            {
                "field": field,
                "operator": operator,
                "matches": outcome,
                "explanation": note,
                "actual_value": str(value) if isinstance(value, Decimal) else value,
                "comparison": node.get("other_field", node.get("value")),
                "comparison_value": str(comparison_value)
                if isinstance(comparison_value, Decimal)
                else comparison_value
                if operator.startswith("field_")
                else node.get("value"),
                "value_source": "derived"
                if field in {"pluIntervalMinutes", "verifiedRepeatEvidence"}
                else "original"
                if field in (record.evidence or {})
                else "retained mapping",
            }
        )
        return outcome

    return visit(tree), explanations


def a7_conditions(policy=None):
    operations = list(policy.operations) if policy else ["EXPORTED", "DESTROYED"]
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
        {
            "field": "currentPackState",
            "operator": "field_equals",
            "other_field": "requestedPackTargetState",
        },
        {"field": "pluIntervalMinutes", "operator": "greater_than", "value": "0"},
    ]
    if policy:
        for field, values in [
            ("sourceMarket", policy.markets),
            ("operationCode", policy.operation_codes),
        ]:
            if values:
                nodes.append({"field": field, "operator": "in", "value": list(values)})
        if policy.max_minutes is not None:
            nodes.append(
                {
                    "field": "pluIntervalMinutes",
                    "operator": "at_most",
                    "value": str(policy.max_minutes),
                }
            )
    return {"all": nodes}


def uses_repeat_evidence(tree):
    key = "all" if "all" in tree else "any" if "any" in tree else None
    return (
        any(uses_repeat_evidence(child) for child in tree[key])
        if key
        else tree.get("field") == "verifiedRepeatEvidence"
    )
