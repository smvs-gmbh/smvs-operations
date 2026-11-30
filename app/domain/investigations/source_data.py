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
)


def original_fields(record, role):
    fields = COMMON_FIELDS + (
        ("organisationID", "sourceLocationID") if role == "end_user" else ()
    )
    source = record.evidence or {}
    return {
        key: source[key]
        for key in fields
        if key in source
        and (source[key] is None or isinstance(source[key], (str, int, float, bool)))
    }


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
