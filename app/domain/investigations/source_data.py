"""Explicit participant source projection; never expose arbitrary new API fields."""

COMMON_FIELDS = (
    "uniqueAlertID",
    "alertDateTime",
    "transactionID",
    "errorCode",
    "errorMessage",
    "operationCode",
    "eventMessage",
    "attemptedOperation",
    "productCodeScheme",
    "productCode",
    "productName",
    "serialNumber",
    "providedBatchNumber",
    "storedBatchNumber",
    "providedExpiryDate",
    "storedExpiryDate",
    "storedNHRN",
    "currentPackState",
    "requestedPackTargetState",
    "sourceMarket",
    "isIntermarket",
    "manualEntry",
    "sourceBusinessProcess",
    "apiVersion",
    "numberOfDecommissionAttempts",
    "numberOfDispenseAttempts",
    "packLastUpdateMarket",
    "packLastUpdateTimestamp",
)


def original_fields(record, role):
    fields = COMMON_FIELDS + (
        ("organisationID", "sourceLocationID") if role == "end_user" else ()
    )
    source = record.evidence or {}
    if role == "end_user" and (
        record.source_location_id
        and source.get("packLastUpdateLocationID") == record.source_location_id
        and record.source_market
        and source.get("packLastUpdateMarket") == record.source_market
    ):
        fields += ("packLastUpdateLocationID",)
    return {
        key: source[key]
        for key in fields
        if key in source
        and (source[key] is None or isinstance(source[key], (str, int, float, bool)))
    }


def original_projection(record, role):
    """Keep raw values authoritative; identify retained, mapped fallbacks explicitly.

    Older synthetic/legacy records may only retain a partial API payload. Never
    reconstruct that payload, use SAI/CRM values, or add private identifier fields.
    An explicit source null (or unsupported value) must not become a mapped value.
    """
    from datetime import UTC

    fields = original_fields(record, role)
    source = record.evidence or {}
    retained = []
    for key, attribute in (
        ("uniqueAlertID", "unique_alert_id"),
        ("alertDateTime", "alert_at"),
        ("transactionID", "transaction_id"),
        ("errorCode", "error_code"),
        ("errorMessage", "error_message"),
        ("productCodeScheme", "product_code_scheme"),
        ("productCode", "product_code"),
        ("serialNumber", "serial_number"),
        ("providedBatchNumber", "provided_batch"),
        ("storedBatchNumber", "stored_batch"),
        ("sourceMarket", "source_market"),
        ("sourceBusinessProcess", "business_process"),
        ("isIntermarket", "is_intermarket"),
    ):
        value = getattr(record, attribute, None)
        if key in source or value is None:
            continue
        if key == "alertDateTime":
            # Mapped timestamps are UTC; they are not the original timestamp text.
            value = value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
            value = value.isoformat().replace("+00:00", "Z")
        elif key == "isIntermarket":
            value = bool(value)
        fields[key] = value
        retained.append(key)
    fields = {key: fields[key] for key in COMMON_FIELDS if key in fields} | {
        key: value for key, value in fields.items() if key not in COMMON_FIELDS
    }
    return {"fields": fields, "retained_fields": retained}


def pack_details(record):
    source = record.evidence or {}
    fallback = {
        key: getattr(record, attribute, None)
        for key, attribute in (
            ("productCodeScheme", "product_code_scheme"),
            ("storedBatchNumber", "stored_batch"),
            ("sourceMarket", "source_market"),
            ("sourceBusinessProcess", "business_process"),
        )
    }
    return [
        {"label": label, "value": source.get(key, fallback.get(key))}
        for label, key in (
            ("Product code scheme", "productCodeScheme"),
            ("Submitted expiry date", "providedExpiryDate"),
            ("Stored batch", "storedBatchNumber"),
            ("Stored expiry date", "storedExpiryDate"),
            ("Reported pack state", "currentPackState"),
            ("Requested target state", "requestedPackTargetState"),
            ("Source market", "sourceMarket"),
            ("Business process", "sourceBusinessProcess"),
        )
    ]


COUNTRIES = {
    "CH": "Switzerland", "LI": "Liechtenstein", "DE": "Germany",
    "AT": "Austria", "FR": "France", "IT": "Italy", "GB": "United Kingdom",
    "IE": "Ireland", "NL": "Netherlands", "BE": "Belgium", "ES": "Spain",
    "PT": "Portugal", "PL": "Poland", "CZ": "Czechia", "SK": "Slovakia",
    "HU": "Hungary", "DK": "Denmark", "SE": "Sweden", "NO": "Norway",
    "FI": "Finland", "GR": "Greece", "RO": "Romania", "BG": "Bulgaria",
    "SI": "Slovenia", "HR": "Croatia", "EE": "Estonia", "LV": "Latvia",
    "LT": "Lithuania", "CY": "Cyprus", "MT": "Malta", "LU": "Luxembourg",
    "IS": "Iceland",
}


def market(value):
    """Display flags only for recognised markets; retain the source code."""
    return {"code": value if isinstance(value, str) else None, "name": COUNTRIES.get(value) if isinstance(value, str) else None, "flag": (
        "".join(chr(127397 + ord(c)) for c in value) if isinstance(value, str) and value in COUNTRIES else None
    )}


def pack_context(record, organisation, location, role):
    """Project names without resolving or exposing a foreign participant."""
    from datetime import datetime, UTC
    from app.domain.investigations.rca import confirmed_location

    source = record.evidence or {}
    own = role == "end_user" and confirmed_location(organisation, location, record)
    previous = source.get("packLastUpdateLocationID", record.last_update_location_id)
    previous_market = source.get("packLastUpdateMarket")
    same = (
        previous == record.source_location_id and previous_market == record.source_market
    ) if previous and record.source_location_id and previous_market and record.source_market else None
    stamp = source.get("packLastUpdateTimestamp")
    if isinstance(stamp, str):
        try:
            parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if parsed.tzinfo:
                stamp = parsed.astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
        except ValueError:
            pass
    return {
        "source_market": market(source.get("sourceMarket", record.source_market)),
        "plu_market": market(source.get("packLastUpdateMarket")),
        "location": None if not record.source_location_id else location.location_name if own and location.location_name else (
            "Your location · name unavailable" if own else "End-user location · identity withheld"
        ),
        "plu_location": (
            (location.location_name or "Your location · name unavailable")
            if own and same is True else "Another location · identity withheld"
            if own and same is False else "End-user location · identity withheld"
            if previous else None
        ),
        "same_location": same,
        "plu_timestamp": stamp,
    }
