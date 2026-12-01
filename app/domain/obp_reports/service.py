"""Bounded CSV validation and atomic, user-confirmed replacement of current reports."""

import base64
import csv
import hashlib
import io
import json
import re
import secrets
from collections import Counter
from datetime import date, timedelta

from sqlalchemy import delete, func, select

from app.core.db.models import ImportMutex
from app.core.db.session import require_runtime_session
from app.domain.obp_reports.models import (
    OBPReportDraft,
    OBPReportReceipt,
    OBPReportSnapshot,
)
from app.integration.artifacts.storage import utcnow

MUTEX = "reference:obp_reports"
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_ROWS = 10000
LABELS = {"pmd_ch": "CH PMD MAHs", "portal": "OBP Portal MAHs"}
HEADERS = {
    "pmd_ch": [
        "[OBP ID]",
        "[OBP Name]",
        "[Market Code]",
        "[EMVS MAH ID]",
        "[MAH Name]",
        "[MAH Country Code]",
        "[OBP SPOC First name]",
        "[OBP SPOC Last Name]",
        "[OBP SPOC Email]",
        "[OBP SPOC Number]",
        "[OBP SPOC A First Name]",
        "[OBP SPOC A Last Name]",
        "[OBP SPOC A Email]",
        "[OBP SPOC A Number]",
    ],
    "portal": [
        "[OBP CP]",
        "[OBP ORG ID]",
        "[OBP Name]",
        "[OBP Registration Country]",
        "[MAH Name]",
        "[MAH Registration Country]",
        "[SPOC first name]",
        "[SPOC last name]",
        "[SPOC email]",
        "[SPOC number]",
        "[SPOC A first name]",
        "[SPOC A last name]",
        "[SPOC A email]",
        "[SPOC A number]",
    ],
}


class ReportError(ValueError):
    pass


class StaleReport(ReportError):
    pass


def fingerprint(value):
    return hashlib.sha256(value).hexdigest()


def report_month(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"20\d{2}-(0[1-9]|1[0-2])", value
    ):
        raise ReportError("Choose a reporting month in YYYY-MM format.")
    result = date.fromisoformat(value + "-01")
    if result > utcnow().date().replace(day=1):
        raise ReportError("The reporting month cannot be in the future.")
    return result


def parse_report(content):
    if not content or len(content) > MAX_FILE_BYTES:
        raise ReportError("Each CSV must contain data and be at most 2 MiB.")
    try:
        text = content.decode("utf-8-sig")
        if "\x00" in text:
            raise ReportError("CSV files cannot contain NUL characters.")
        delimiter = (
            ";"
            if text.splitlines()[0].count(";") > text.splitlines()[0].count(",")
            else ","
        )
        reader = csv.reader(
            io.StringIO(text, newline=""), delimiter=delimiter, strict=True
        )
        headers = [h.strip() for h in next(reader, [])]
        if (
            len(headers) > 40
            or len(set(headers)) != len(headers)
            or any(not h or len(h) > 200 for h in headers)
        ):
            raise ReportError("The CSV has invalid or duplicate column headings.")
        kinds = [
            kind for kind, required in HEADERS.items() if set(required) <= set(headers)
        ]
        if len(kinds) != 1:
            raise ReportError(
                "The CSV headings do not identify one supported EMVO report type."
            )
        kind = kinds[0]
        rows = []
        for line in reader:
            if not line or all(not v.strip() for v in line):
                continue
            if len(line) != len(headers) or any(len(v) > 4096 for v in line):
                raise ReportError(
                    "A CSV row has an unexpected number of columns or an oversized value."
                )
            if len(rows) >= MAX_ROWS:
                raise ReportError("A report may contain at most 10,000 rows.")
            row = dict(zip(headers, line, strict=True))
            for field in (
                ["[OBP CP]", "[OBP ORG ID]"] if kind == "portal" else ["[OBP ID]"]
            ):
                value = row[field].strip()
                if value and not re.fullmatch(r"[0-9]{1,100}", value):
                    raise ReportError(
                        "OBP identifiers must be supplied as numeric text."
                    )
            required = (
                ["[MAH Name]", "[OBP Name]", "[OBP CP]"]
                if kind == "portal"
                else ["[MAH Name]", "[OBP Name]", "[OBP ID]", "[EMVS MAH ID]"]
            )
            if any(not row[k].strip() for k in required):
                raise ReportError(
                    "A row is missing a required MAH, OBP or source identifier."
                )
            if kind == "pmd_ch" and row["[Market Code]"].strip() != "CH":
                raise ReportError("The CH PMD report must contain only Market Code CH.")
            rows.append(row)
        if not rows:
            raise ReportError("The CSV has no data rows.")
    except (UnicodeDecodeError, csv.Error, IndexError) as exc:
        raise ReportError("Use a valid UTF-8 CSV file with complete rows.") from exc
    unique = list(dict.fromkeys(tuple(row.items()) for row in rows))
    effective = [dict(row) for row in unique]
    warnings = []
    if len(effective) != len(rows):
        warnings.append(
            f"{len(rows) - len(effective)} exact duplicate rows retained in the source file; counted once in the directory."
        )
    if kind == "portal":
        missing = sum(not r["[OBP ORG ID]"].strip() for r in effective)
        if missing:
            warnings.append(
                f"{missing} rows have no OBP organisation ID. They remain separate CP entries and are not joined to CH uploaders."
            )
    else:
        counts = Counter(r["[EMVS MAH ID]"].strip() for r in effective)
        repeated = sum(n > 1 for n in counts.values())
        if repeated:
            warnings.append(
                f"{repeated} EMVS MAH IDs have multiple source relationships. All relationships are retained."
            )
        missing = sum(not r["[MAH Country Code]"].strip() for r in effective)
        if missing:
            warnings.append(f"{missing} rows have no MAH country code.")
    if any(len(r["[MAH Name]"].strip()) < 3 for r in effective):
        warnings.append(
            "At least one MAH name is unusually short. Review the source; it is not corrected automatically."
        )
    return {
        "kind": kind,
        "headers": headers,
        "rows": effective,
        "source_rows": len(rows),
        "duplicates": len(rows) - len(effective),
        "warnings": warnings,
    }


def current(session):
    return {s.kind: s for s in session.scalars(select(OBPReportSnapshot))}


def make_draft(session, actor, month, files):
    require_runtime_session(session)
    month = report_month(month)
    if not isinstance(files, list) or not 1 <= len(files) <= 2:
        raise ReportError("Choose one or two EMVO CSV files.")
    snapshots = current(session)
    prepared = []
    seen = set()
    for item in files:
        if not isinstance(item, dict) or set(item) != {"filename", "content"}:
            raise ReportError("Invalid file upload.")
        filename = item["filename"]
        encoded = item["content"]
        if (
            not isinstance(filename, str)
            or not 1 <= len(filename) <= 255
            or not filename.lower().endswith(".csv")
            or any(ord(c) < 32 for c in filename)
            or "/" in filename
            or "\\" in filename
        ):
            raise ReportError("Choose CSV files with plain file names.")
        if not isinstance(encoded, str) or len(encoded) > MAX_FILE_BYTES * 4 // 3 + 8:
            raise ReportError("The CSV file is too large.")
        try:
            content = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError) as exc:
            raise ReportError("Invalid CSV upload encoding.") from exc
        parsed = parse_report(content)
        kind = parsed["kind"]
        if kind in seen:
            raise ReportError("Upload at most one file of each report type.")
        seen.add(kind)
        previous = snapshots.get(kind)
        if previous and month < previous.report_month:
            raise ReportError(
                "An older reporting month cannot replace the current snapshot."
            )
        prepared.append(
            {
                "filename": filename,
                "content": encoded,
                "sha256": fingerprint(content),
                "parsed": parsed,
                "expected_version": previous.version if previous else 0,
            }
        )
    now = utcnow()
    session.execute(delete(OBPReportDraft).where(OBPReportDraft.expires_at <= now))
    if (
        session.scalar(
            select(func.count())
            .select_from(OBPReportDraft)
            .where(OBPReportDraft.actor == actor)
        )
        >= 5
    ):
        raise ReportError(
            "Five previews are already open. Confirm or cancel one before uploading again."
        )
    token = secrets.token_urlsafe(32)
    payload = {"report_month": month.isoformat(), "files": prepared}
    if len(json.dumps(payload).encode("utf-8")) > 8 * 1024 * 1024:
        raise ReportError(
            "The reports are too large for one preview. Upload the report types separately."
        )
    session.add(
        OBPReportDraft(
            token_hash=fingerprint(token.encode()),
            actor=actor,
            expires_at=now + timedelta(minutes=30),
            payload=payload,
        )
    )
    session.commit()
    return token


def draft(session, token, actor, *, lock=False):
    if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        raise ReportError("This import preview is unavailable. Upload the files again.")
    statement = select(OBPReportDraft).where(
        OBPReportDraft.token_hash == fingerprint(token.encode()),
        OBPReportDraft.actor == actor,
    )
    if lock:
        statement = statement.with_for_update()
    row = session.scalar(statement)
    if not row or row.expires_at <= utcnow():
        raise ReportError(
            "This import preview has expired or belongs to another user. Upload the files again."
        )
    return row


def publish(session, token, actor):
    require_runtime_session(session)
    if (
        session.scalar(
            select(ImportMutex).where(ImportMutex.import_key == MUTEX).with_for_update()
        )
        is None
    ):
        raise ReportError(
            "The OBP report import is not configured. Run the database migration."
        )
    preview = draft(session, token, actor, lock=True)
    snapshots = current(session)
    payload = preview.payload
    # Validate every expected version before writing either report.
    for item in payload["files"]:
        previous = snapshots.get(item["parsed"]["kind"])
        if (previous.version if previous else 0) != item["expected_version"]:
            raise StaleReport(
                "A current report changed after this preview. Upload the files again before replacing it."
            )
    receipts = []
    now = utcnow()
    for item in payload["files"]:
        parsed = item["parsed"]
        kind = parsed["kind"]
        previous = snapshots.get(kind)
        same = bool(
            previous
            and previous.sha256 == item["sha256"]
            and str(previous.report_month) == payload["report_month"]
        )
        version = (previous.version if previous else 0) + (0 if same else 1)
        receipts.append(
            {
                "kind": kind,
                "filename": item["filename"],
                "sha256": item["sha256"],
                "report_month": payload["report_month"],
                "version": version,
                "previous_version": previous.version if previous else None,
                "previous_sha256": previous.sha256 if previous else None,
                "source_rows": parsed["source_rows"],
                "directory_rows": len(parsed["rows"]),
                "duplicates": parsed["duplicates"],
                "unchanged": same,
            }
        )
        if same:
            continue
        if previous is None:
            previous = OBPReportSnapshot(kind=kind)
            session.add(previous)
        previous.version = version
        previous.report_month = date.fromisoformat(payload["report_month"])
        previous.filename = item["filename"]
        previous.sha256 = item["sha256"]
        previous.source_bytes = base64.b64decode(item["content"])
        previous.data = parsed
        previous.imported_at = now
        previous.imported_by = actor
    receipt = OBPReportReceipt(
        occurred_at=now,
        actor=actor,
        metadata_json={"parser_version": "emvo-obp-csv-1", "reports": receipts},
    )
    session.add(receipt)
    session.delete(preview)
    session.commit()
    return receipts


def purge_drafts(factory):
    """Delete expired temporary previews; current reports and receipts are untouched."""
    with factory() as session:
        require_runtime_session(session)
        result = session.execute(
            delete(OBPReportDraft).where(OBPReportDraft.expires_at <= utcnow())
        )
        session.commit()
        return result.rowcount
