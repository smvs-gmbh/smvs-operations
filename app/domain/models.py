from datetime import date, datetime
from decimal import Decimal
from typing import Any, ClassVar

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.mysql import DATETIME, MEDIUMBLOB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.models import Base
from app.registration.models import ReceiptColumns

DOMAIN_TABLES = {
    "mapping_runs",
    "current_publications",
    "products",
    "product_source_records",
    "product_versions",
    "batches",
    "sai_holders",
    "sai_preparations",
    "sai_packages",
    "product_reference_matches",
}


def evidence_row():
    return mapped_column(
        ForeignKey("staging_rows.id", ondelete="SET NULL"), nullable=True
    )


class MappingRun(Base):
    __tablename__ = "mapping_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    input_key: Mapped[str] = mapped_column(String(64), unique=True)
    snapshot_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    sai_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    source_namespace: Mapped[str] = mapped_column(String(255))
    mapping_version: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(40))
    attempt_count: Mapped[int] = mapped_column(Integer, default=1)
    started_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    statistics: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    failure_message: Mapped[str | None] = mapped_column(Text)


class CurrentPublication(Base):
    __tablename__ = "current_publications"
    name: Mapped[str] = mapped_column(String(100), primary_key=True)
    mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))
    source_namespace: Mapped[str] = mapped_column(String(255))
    snapshot_date: Mapped[date] = mapped_column(Date)
    sai_exported_at: Mapped[datetime] = mapped_column(DateTime)
    published_at: Mapped[datetime] = mapped_column(DateTime)


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    identity_key: Mapped[str] = mapped_column(String(64), unique=True)
    gtin14: Mapped[str | None] = mapped_column(String(14), unique=True)
    first_observed_at: Mapped[datetime] = mapped_column(DateTime)


class ProductSourceRecord(Base):
    __tablename__ = "product_source_records"
    __table_args__ = (
        Index(
            "ix_product_sources_namespace_observed", "source_namespace", "is_observed"
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    source_key: Mapped[str] = mapped_column(String(64), unique=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    source_namespace: Mapped[str] = mapped_column(String(255))
    code_scheme: Mapped[str] = mapped_column(String(100))
    source_code: Mapped[str] = mapped_column(String(100))
    reported_version: Mapped[int | None] = mapped_column(Integer)
    reported_version_text: Mapped[str] = mapped_column(String(100))
    product_state: Mapped[str | None] = mapped_column(String(100))
    pack_count: Mapped[int | None] = mapped_column(BigInteger)
    active_pack_count: Mapped[int | None] = mapped_column(BigInteger)
    is_observed: Mapped[int] = mapped_column(Integer)
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class ProductVersion(Base):
    __tablename__ = "product_versions"
    __table_args__ = (Index("ix_product_versions_source", "product_source_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    version_key: Mapped[str] = mapped_column(String(64), unique=True)
    product_source_id: Mapped[int] = mapped_column(
        ForeignKey("product_source_records.id")
    )
    version_number: Mapped[int | None] = mapped_column(Integer)
    source_version_value: Mapped[str] = mapped_column(String(100))
    detail_status: Mapped[str] = mapped_column(String(40))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))


class Batch(Base):
    __tablename__ = "batches"
    __table_args__ = (
        Index("ix_batches_product_observed", "product_source_id", "is_observed"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    batch_key: Mapped[str] = mapped_column(String(64), unique=True)
    product_source_id: Mapped[int] = mapped_column(
        ForeignKey("product_source_records.id")
    )
    product_version_id: Mapped[int] = mapped_column(ForeignKey("product_versions.id"))
    batch_code: Mapped[str] = mapped_column(String(100))
    expiry_source_text: Mapped[str | None] = mapped_column(String(100))
    batch_state: Mapped[str | None] = mapped_column(String(100))
    pack_count: Mapped[int | None] = mapped_column(BigInteger)
    active_pack_count: Mapped[int | None] = mapped_column(BigInteger)
    is_observed: Mapped[int] = mapped_column(Integer)
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class SAIHolder(Base):
    __tablename__ = "sai_holders"
    id: Mapped[int] = mapped_column(primary_key=True)
    holder_key: Mapped[str] = mapped_column(String(64), unique=True)
    partner_number: Mapped[str] = mapped_column(String(100))
    company_name: Mapped[str | None] = mapped_column(Text)
    gln: Mapped[str | None] = mapped_column(String(100))
    is_observed: Mapped[int] = mapped_column(Integer)
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class SAIPreparation(Base):
    __tablename__ = "sai_preparations"
    id: Mapped[int] = mapped_column(primary_key=True)
    preparation_key: Mapped[str] = mapped_column(String(64), unique=True)
    approval_number: Mapped[str] = mapped_column(String(100))
    preparation_name: Mapped[str | None] = mapped_column(Text)
    holder_id: Mapped[int | None] = mapped_column(ForeignKey("sai_holders.id"))
    atc_code: Mapped[str | None] = mapped_column(String(100))
    approval_status: Mapped[str | None] = mapped_column(String(100))
    is_observed: Mapped[int] = mapped_column(Integer)
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class SAIPackage(Base):
    __tablename__ = "sai_packages"
    __table_args__ = (Index("ix_sai_packages_gtin_observed", "gtin14", "is_observed"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    package_key: Mapped[str] = mapped_column(String(64), unique=True)
    preparation_id: Mapped[int] = mapped_column(ForeignKey("sai_preparations.id"))
    sequence_number: Mapped[str] = mapped_column(String(100))
    package_code: Mapped[str] = mapped_column(String(100))
    source_gtin: Mapped[str | None] = mapped_column(String(100))
    gtin14: Mapped[str | None] = mapped_column(String(14))
    description_de: Mapped[str | None] = mapped_column(Text)
    description_fr: Mapped[str | None] = mapped_column(Text)
    approval_status: Mapped[str | None] = mapped_column(String(100))
    is_observed: Mapped[int] = mapped_column(Integer)
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class ProductReferenceMatch(Base):
    __tablename__ = "product_reference_matches"
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    sai_package_id: Mapped[int | None] = mapped_column(ForeignKey("sai_packages.id"))
    match_status: Mapped[str] = mapped_column(String(40), index=True)
    match_reason: Mapped[str] = mapped_column(String(100))
    last_mapping_run_id: Mapped[int] = mapped_column(ForeignKey("mapping_runs.id"))


PARTICIPANT_TABLES = {
    "participant_mapping_runs",
    "participant_publications",
    "local_organisations",
    "local_locations",
}
DOMAIN_TABLES.update(PARTICIPANT_TABLES)


class ParticipantMappingRun(Base):
    __tablename__ = "participant_mapping_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    input_key: Mapped[str] = mapped_column(String(64), unique=True)
    snapshot_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    source_namespace: Mapped[str] = mapped_column(String(255))
    mapping_version: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(40))
    attempt_count: Mapped[int] = mapped_column(Integer, default=1)
    started_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    statistics: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    failure_message: Mapped[str | None] = mapped_column(Text)


class ParticipantPublication(Base):
    __tablename__ = "participant_publications"
    name: Mapped[str] = mapped_column(String(100), primary_key=True)
    mapping_run_id: Mapped[int] = mapped_column(
        ForeignKey("participant_mapping_runs.id")
    )
    source_namespace: Mapped[str] = mapped_column(String(255))
    snapshot_date: Mapped[date] = mapped_column(Date)
    published_at: Mapped[datetime] = mapped_column(DateTime)


class LocalOrganisation(Base):
    __tablename__ = "local_organisations"
    __table_args__ = (
        Index("ix_local_org_namespace_observed", "source_namespace", "is_observed"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    source_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    source_organisation_id: Mapped[str] = mapped_column(String(100))
    organisation_name: Mapped[str | None] = mapped_column(Text)
    organisation_type: Mapped[str | None] = mapped_column(String(100))
    organisation_subtype: Mapped[str | None] = mapped_column(String(100))
    organisation_status: Mapped[str | None] = mapped_column(String(100))
    creation_date_text: Mapped[str | None] = mapped_column(Text)
    registration_date_text: Mapped[str | None] = mapped_column(Text)
    expiry_date_text: Mapped[str | None] = mapped_column(Text)
    is_observed: Mapped[int] = mapped_column(Integer)
    last_participant_run_id: Mapped[int] = mapped_column(
        ForeignKey("participant_mapping_runs.id")
    )
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class LocalLocation(Base):
    __tablename__ = "local_locations"
    __table_args__ = (
        Index(
            "ix_local_location_namespace_observed", "source_namespace", "is_observed"
        ),
        Index("ix_local_location_org_observed", "organisation_id", "is_observed"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    source_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    source_location_id: Mapped[str] = mapped_column(String(100))
    source_organisation_id: Mapped[str | None] = mapped_column(String(100))
    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("local_organisations.id")
    )
    organisation_link_status: Mapped[str] = mapped_column(String(40))
    location_name: Mapped[str | None] = mapped_column(Text)
    location_status: Mapped[str | None] = mapped_column(String(100))
    address: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(255))
    postal_code: Mapped[str | None] = mapped_column(String(100))
    legitimacy_information: Mapped[str | None] = mapped_column(Text)
    equipment_count: Mapped[int | None] = mapped_column(BigInteger)
    creation_date_text: Mapped[str | None] = mapped_column(Text)
    is_observed: Mapped[int] = mapped_column(Integer)
    last_participant_run_id: Mapped[int] = mapped_column(
        ForeignKey("participant_mapping_runs.id")
    )
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


ACTIVITY_TABLES = {"activity_publications", "activity_days", "activity_facts"}
DOMAIN_TABLES.update(ACTIVITY_TABLES)


class ActivityPublication(Base):
    """Acceptance of an immutable extracted report, independent from acquisition."""

    __tablename__ = "activity_publications"
    id: Mapped[int] = mapped_column(primary_key=True)
    input_key: Mapped[str] = mapped_column(String(64), unique=True)
    processing_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    source_namespace: Mapped[str] = mapped_column(String(255))
    mapping_version: Mapped[str] = mapped_column(String(100))
    period_start: Mapped[date] = mapped_column(Date)
    period_end: Mapped[date] = mapped_column(Date)
    source_requested_at: Mapped[datetime] = mapped_column(DateTime)
    published_at: Mapped[datetime] = mapped_column(DateTime)
    statistics: Mapped[dict[str, Any]] = mapped_column(JSON)


class ActivityDay(Base):
    """Complete published coverage, including sections with no activity rows."""

    __tablename__ = "activity_days"
    __table_args__ = (
        Index("ix_activity_day_namespace_date", "source_namespace", "activity_date"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    day_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    section: Mapped[str] = mapped_column(String(40))
    activity_date: Mapped[date] = mapped_column(Date)
    publication_id: Mapped[int] = mapped_column(ForeignKey("activity_publications.id"))


class ActivityFact(Base):
    __tablename__ = "activity_facts"
    __table_args__ = (
        Index("ix_activity_fact_namespace_date", "source_namespace", "activity_date"),
        Index(
            "ix_activity_fact_organisation",
            "source_namespace",
            "source_organisation_id",
            "activity_date",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    fact_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    section: Mapped[str] = mapped_column(String(40))
    activity_date: Mapped[date] = mapped_column(Date)
    source_organisation_id: Mapped[str | None] = mapped_column(String(100))
    organisation_name: Mapped[str | None] = mapped_column(Text)
    organisation_type: Mapped[str] = mapped_column(String(100))
    market: Mapped[str | None] = mapped_column(String(100))
    business_process: Mapped[str] = mapped_column(String(255))
    metric_kind: Mapped[str] = mapped_column(String(40))
    metric_value: Mapped[Decimal] = mapped_column(Numeric(35, 15))
    transaction_count: Mapped[int] = mapped_column(BigInteger)
    exception_count: Mapped[int] = mapped_column(BigInteger)
    publication_id: Mapped[int] = mapped_column(ForeignKey("activity_publications.id"))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


EXCEPTION_TABLES = {"exception_publications", "nmvs_exceptions", "exception_revisions"}
DOMAIN_TABLES.update(EXCEPTION_TABLES)


class ExceptionPublication(Base):
    __tablename__ = "exception_publications"
    id: Mapped[int] = mapped_column(primary_key=True)
    input_key: Mapped[str] = mapped_column(String(64), unique=True)
    processing_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    source_namespace: Mapped[str] = mapped_column(String(255))
    mapping_version: Mapped[str] = mapped_column(String(100))
    period_start: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    period_end: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    query_started_at: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    captured_at: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    published_at: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    statistics: Mapped[dict[str, Any]] = mapped_column(JSON)


class NMVSException(Base):
    __tablename__ = "nmvs_exceptions"
    __table_args__ = (
        Index("ix_exceptions_namespace_date", "source_namespace", "alert_at"),
        Index(
            "ix_exceptions_product_serial",
            "source_namespace",
            "product_code",
            "serial_number",
        ),
        Index("ix_exceptions_error_date", "error_code", "alert_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    alert_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    unique_alert_id: Mapped[str] = mapped_column(String(100))
    alert_at: Mapped[datetime | None] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    timestamp_status: Mapped[str] = mapped_column(String(40))
    transaction_id: Mapped[str | None] = mapped_column(String(100))
    error_code: Mapped[str | None] = mapped_column(String(100))
    error_message: Mapped[str | None] = mapped_column(Text)
    product_code_scheme: Mapped[str | None] = mapped_column(String(100))
    product_code: Mapped[str | None] = mapped_column(String(100))
    gtin14: Mapped[str | None] = mapped_column(String(14))
    serial_number: Mapped[str | None] = mapped_column(String(100))
    provided_batch: Mapped[str | None] = mapped_column(String(100))
    stored_batch: Mapped[str | None] = mapped_column(String(100))
    organisation_id: Mapped[str | None] = mapped_column(String(100))
    source_location_id: Mapped[str | None] = mapped_column(String(100))
    last_update_location_id: Mapped[str | None] = mapped_column(String(100))
    source_market: Mapped[str | None] = mapped_column(String(100))
    business_process: Mapped[str | None] = mapped_column(String(255))
    is_intermarket: Mapped[int | None] = mapped_column(Integer)
    payload_hash: Mapped[str] = mapped_column(String(64))
    selection_time: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    first_observed_at: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    last_observed_at: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    last_publication_id: Mapped[int] = mapped_column(
        ForeignKey("exception_publications.id")
    )
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


class ExceptionRevision(Base):
    __tablename__ = "exception_revisions"
    id: Mapped[int] = mapped_column(primary_key=True)
    revision_key: Mapped[str] = mapped_column(String(64), unique=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("nmvs_exceptions.id"))
    publication_id: Mapped[int] = mapped_column(ForeignKey("exception_publications.id"))
    observed_at: Mapped[datetime] = mapped_column(
        DateTime().with_variant(DATETIME(fsp=6), "mysql")
    )
    payload_hash: Mapped[str] = mapped_column(String(64))
    source_row_id: Mapped[int | None] = evidence_row()
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON)


PACK_AUDIT_TABLES = {"pack_audit_reports", "pack_audit_requests"}
DOMAIN_TABLES.update(PACK_AUDIT_TABLES)


class PackAuditReport(Base):
    __tablename__ = "pack_audit_reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    version_key: Mapped[str] = mapped_column(String(64), unique=True)
    signature_key: Mapped[str] = mapped_column(String(64), index=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    code_scheme: Mapped[str] = mapped_column(String(100))
    product_code: Mapped[str] = mapped_column(String(100))
    serial_number: Mapped[str] = mapped_column(String(100))
    processing_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    acquired_artifact_id: Mapped[int] = mapped_column(
        ForeignKey("acquired_artifacts.id")
    )
    captured_at: Mapped[datetime] = mapped_column(DateTime)
    source_data_as_of: Mapped[str | None] = mapped_column(String(100))
    is_example: Mapped[int] = mapped_column(Integer)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON)
    events_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON)


class PackAuditRequest(Base):
    __tablename__ = "pack_audit_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    signature_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    code_scheme: Mapped[str] = mapped_column(String(100))
    product_code: Mapped[str] = mapped_column(String(100))
    serial_number: Mapped[str] = mapped_column(String(100))
    requested_for_exception_id: Mapped[int | None] = mapped_column(
        ForeignKey("nmvs_exceptions.id")
    )
    request_title: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(40), index=True)
    attempt_count: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    requested_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    retry_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_error: Mapped[str | None] = mapped_column(Text)
    latest_report_id: Mapped[int | None] = mapped_column(
        ForeignKey("pack_audit_reports.id")
    )


UPLOAD_TABLES = {"upload_reports", "upload_requests"}
DOMAIN_TABLES.update(UPLOAD_TABLES)


class UploadReport(Base):
    __tablename__ = "upload_reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    version_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255), index=True)
    period_start: Mapped[datetime] = mapped_column(DateTime)
    period_end: Mapped[datetime] = mapped_column(DateTime)
    acquired_artifact_id: Mapped[int] = mapped_column(
        ForeignKey("acquired_artifacts.id")
    )
    processing_run_id: Mapped[int] = mapped_column(ForeignKey("processing_runs.id"))
    captured_at: Mapped[datetime] = mapped_column(DateTime)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON)
    events_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON)


class UploadRequest(Base):
    __tablename__ = "upload_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    request_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    period_start: Mapped[datetime] = mapped_column(DateTime)
    period_end: Mapped[datetime] = mapped_column(DateTime)
    request_title: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(40), index=True)
    attempt_count: Mapped[int] = mapped_column(Integer)
    requested_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    retry_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_error: Mapped[str | None] = mapped_column(Text)
    latest_report_id: Mapped[int | None] = mapped_column(
        ForeignKey("upload_reports.id")
    )


IMPORT_CONTROL_TABLES = {
    "manual_import_requests",
    "manual_import_attempts",
    "scheduler_heartbeats",
}
DOMAIN_TABLES.update(IMPORT_CONTROL_TABLES)


class ManualImportRequest(Base):
    __tablename__ = "manual_import_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("import_schedules.id"))
    request_key: Mapped[str] = mapped_column(String(64), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(40), index=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    requested_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    retry_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_error: Mapped[str | None] = mapped_column(Text)


class ManualImportAttempt(Base):
    __tablename__ = "manual_import_attempts"
    execution_id: Mapped[int] = mapped_column(
        ForeignKey("import_executions.id"), primary_key=True
    )
    request_id: Mapped[int] = mapped_column(
        ForeignKey("manual_import_requests.id"), index=True
    )


class SchedulerHeartbeat(Base):
    __tablename__ = "scheduler_heartbeats"
    worker_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20))


DOMAIN_TABLES.update({"exception_reviews", "exception_review_events"})


class ExceptionReview(Base):
    __tablename__ = "exception_reviews"
    exception_id: Mapped[int] = mapped_column(
        ForeignKey("nmvs_exceptions.id"), primary_key=True
    )
    version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(20), index=True)
    cause: Mapped[str] = mapped_column(Text)
    findings: Mapped[str] = mapped_column(Text)
    next_action: Mapped[str] = mapped_column(Text)
    due_date: Mapped[date | None] = mapped_column(Date)
    review_reason: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime)
    basis_payload_hash: Mapped[str] = mapped_column(String(64))
    analysis: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    resolution: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    __mapper_args__: ClassVar[dict] = {"version_id_col": version}


class ExceptionReviewEvent(Base):
    __tablename__ = "exception_review_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int] = mapped_column(
        ForeignKey("nmvs_exceptions.id"), index=True
    )
    occurred_at: Mapped[datetime] = mapped_column(DateTime)
    actor: Mapped[str] = mapped_column(String(100))
    before: Mapped[dict[str, Any]] = mapped_column(JSON)
    after: Mapped[dict[str, Any]] = mapped_column(JSON)
    originating_exception_id: Mapped[int] = mapped_column(
        ForeignKey("nmvs_exceptions.id")
    )


DOMAIN_TABLES.add("intelligence_rule_revisions")


class IntelligenceRuleRevision(Base):
    __tablename__ = "intelligence_rule_revisions"
    __table_args__ = (
        Index(
            "uq_intelligence_rule_revision", "source_namespace", "version", unique=True
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    version: Mapped[int] = mapped_column(Integer)
    operation: Mapped[str] = mapped_column(String(20))
    market: Mapped[str] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    automatic_config: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True), nullable=True)


DOMAIN_TABLES.add("intelligence_rule_progress")


class IntelligenceRuleProgress(Base):
    __tablename__ = "intelligence_rule_progress"
    source_namespace: Mapped[str] = mapped_column(String(255), primary_key=True)
    rule_version: Mapped[int] = mapped_column(Integer, default=0)
    cursor_id: Mapped[int] = mapped_column(Integer, default=0)
    evaluations: Mapped[int] = mapped_column(BigInteger, default=0)
    completions: Mapped[int] = mapped_column(BigInteger, default=0)
    last_tick_at: Mapped[datetime | None] = mapped_column(DateTime)


DOMAIN_TABLES.update({"exception_rules", "exception_rule_revisions"})


class ExceptionRule(Base):
    __tablename__ = "exception_rules"
    __table_args__ = (UniqueConstraint("source_namespace", "legacy_key", name="uq_exception_rule_legacy"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    source_namespace: Mapped[str] = mapped_column(String(255), index=True)
    legacy_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    name: Mapped[str] = mapped_column(String(150))
    version: Mapped[int] = mapped_column(Integer, default=1)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    configuration: Mapped[dict[str, Any]] = mapped_column(JSON)
    cursor_id: Mapped[int] = mapped_column(Integer, default=0)
    evaluations: Mapped[int] = mapped_column(BigInteger, default=0)
    actions: Mapped[int] = mapped_column(BigInteger, default=0)
    last_tick_at: Mapped[datetime | None] = mapped_column(DateTime)


class ExceptionRuleRevision(Base):
    __tablename__ = "exception_rule_revisions"
    __table_args__ = (UniqueConstraint("rule_id", "version", name="uq_exception_rule_version"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("exception_rules.id"), index=True)
    version: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(150))
    enabled: Mapped[bool] = mapped_column(Boolean)
    configuration: Mapped[dict[str, Any]] = mapped_column(JSON)
    actor: Mapped[str] = mapped_column(String(100))
    reason: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime)


DOMAIN_TABLES.update({"crm_mahs", "crm_contacts", "end_user_import_reviews", "crm_end_users"})


class CRMMah(Base):
    __tablename__ = "crm_mahs"

    id: Mapped[int] = mapped_column(primary_key=True)
    airtable_id: Mapped[str | None] = mapped_column(String(100), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    gln: Mapped[str | None] = mapped_column(String(100))
    uid: Mapped[str | None] = mapped_column(String(100))
    registration_checked: Mapped[int | None] = mapped_column(Integer)
    contract_status: Mapped[str] = mapped_column(String(20))
    profile: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True))
    parent_company_id: Mapped[int | None] = mapped_column(
        ForeignKey("crm_mahs.id", name="fk_crm_mahs_parent_company", ondelete="SET NULL")
    )
    source_row_id: Mapped[int | None] = evidence_row()
    archived_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime)
    version: Mapped[int] = mapped_column(Integer, default=1)

    __mapper_args__: ClassVar[dict] = {"version_id_col": version}


DOMAIN_TABLES.add("crm_record_notes")

CRM_NOTE_OWNERS = (
    "mah_id", "agreement_id", "self_declaration_id", "contact_id", "end_user_id", "it_supplier_key",
)


class CRMRecordNote(Base):
    __tablename__ = "crm_record_notes"
    __table_args__ = (
        CheckConstraint("flag IN ('important', 'review_later')", name="ck_crm_record_note_flag"),
        CheckConstraint(
            " + ".join(f"(CASE WHEN {owner} IS NULL THEN 0 ELSE 1 END)" for owner in CRM_NOTE_OWNERS)
            + " = 1",
            name="ck_crm_record_note_owner",
        ).ddl_if(
            callable_=lambda ddl, target, bind, **kw: kw["dialect"].name not in {"mysql", "mariadb"}
        ),
        *(Index(f"ix_crm_record_notes_{owner}_status", owner, "completed_at") for owner in CRM_NOTE_OWNERS),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    mah_id: Mapped[int | None] = mapped_column(ForeignKey("crm_mahs.id", ondelete="CASCADE"))
    agreement_id: Mapped[int | None] = mapped_column(ForeignKey("crm_agreements.id", ondelete="CASCADE"))
    self_declaration_id: Mapped[int | None] = mapped_column(
        ForeignKey("crm_self_declarations.id", ondelete="CASCADE")
    )
    contact_id: Mapped[int | None] = mapped_column(ForeignKey("crm_contacts.id", ondelete="CASCADE"))
    end_user_id: Mapped[int | None] = mapped_column(ForeignKey("crm_end_users.id", ondelete="CASCADE"))
    it_supplier_key: Mapped[str | None] = mapped_column(String(64))
    author_id: Mapped[int] = mapped_column(ForeignKey("portal_users.id"))
    text: Mapped[str] = mapped_column(Text)
    flag: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)


class CRMContact(Base):
    __tablename__ = "crm_contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    airtable_id: Mapped[str] = mapped_column(String(100), unique=True)
    label: Mapped[str] = mapped_column(Text)
    function: Mapped[str | None] = mapped_column(Text)
    source_row_id: Mapped[int | None] = evidence_row()
    profile: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True))
    archived_at: Mapped[datetime | None] = mapped_column(DateTime)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    __mapper_args__: ClassVar[dict] = {"version_id_col": version}

    @property
    def display_name(self):
        profile = self.profile or {}
        return " ".join(filter(None, (profile.get("first_name"), profile.get("last_name")))) or self.label


class EndUserImportReview(Base):
    __tablename__ = "end_user_import_reviews"

    staging_row_id: Mapped[int] = mapped_column(
        ForeignKey("staging_rows.id", ondelete="CASCADE"), primary_key=True
    )


class CRMEndUser(Base):
    __tablename__ = "crm_end_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    source_row_id: Mapped[int | None] = mapped_column(ForeignKey("staging_rows.id"), unique=True)
    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("local_organisations.id"), unique=True
    )
    link_origin: Mapped[str | None] = mapped_column(String(20))
    profile: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True))
    archived_at: Mapped[datetime | None] = mapped_column(DateTime)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    __mapper_args__: ClassVar[dict] = {"version_id_col": version}


AUTH_TABLES = {"portal_users", "portal_passkeys", "portal_auth_tokens"}
DOMAIN_TABLES.update(AUTH_TABLES)


class PortalUser(Base):
    __tablename__ = "portal_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    handle: Mapped[str] = mapped_column(String(64), unique=True)
    is_admin: Mapped[int] = mapped_column(Integer)
    is_nmvo: Mapped[int] = mapped_column(Integer)
    disabled_at: Mapped[datetime | None] = mapped_column(DateTime)


class PortalPasskey(Base):
    __tablename__ = "portal_passkeys"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("portal_users.id", ondelete="CASCADE"))
    credential_id: Mapped[str] = mapped_column(Text)
    public_key: Mapped[str] = mapped_column(Text)
    sign_count: Mapped[int] = mapped_column(BigInteger)


class PortalAuthToken(Base):
    __tablename__ = "portal_auth_tokens"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    kind: Mapped[str] = mapped_column(String(20))
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("portal_users.id", ondelete="CASCADE"), index=True
    )
    challenge: Mapped[str | None] = mapped_column(String(64))
    invitation_id: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)


DOMAIN_TABLES.update({"crm_agreements", "crm_agreement_exclusions", "crm_agreement_mah_links"})


class CRMAgreement(Base):
    __tablename__ = "crm_agreements"

    id: Mapped[int] = mapped_column(primary_key=True)
    contract_id: Mapped[str] = mapped_column(String(100), unique=True)
    contractor: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(40))
    signing_date: Mapped[date | None] = mapped_column(Date)
    mahs: Mapped[list[CRMMah]] = relationship(
        secondary="crm_agreement_mah_links", order_by=(CRMMah.name, CRMMah.id)
    )
    source_row_id: Mapped[int | None] = evidence_row()


class CRMAgreementMAH(Base):
    __tablename__ = "crm_agreement_mah_links"

    agreement_id: Mapped[int] = mapped_column(
        ForeignKey("crm_agreements.id", ondelete="CASCADE"), primary_key=True
    )
    mah_id: Mapped[int] = mapped_column(
        ForeignKey("crm_mahs.id", ondelete="CASCADE"), primary_key=True, index=True
    )


class CRMAgreementExclusion(Base):
    __tablename__ = "crm_agreement_exclusions"

    artifact_id: Mapped[int] = mapped_column(
        ForeignKey("acquired_artifacts.id", ondelete="CASCADE"), primary_key=True
    )


DOMAIN_TABLES.add("crm_mah_transfers")


class CRMMahTransfer(Base):
    __tablename__ = "crm_mah_transfers"

    source_mah_id: Mapped[int] = mapped_column(ForeignKey("crm_mahs.id"), primary_key=True)
    target_mah_id: Mapped[int] = mapped_column(ForeignKey("crm_mahs.id"), index=True)
    note: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime)


DOMAIN_TABLES.add("crm_self_declarations")


class CRMSelfDeclaration(Base):
    __tablename__ = "crm_self_declarations"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_key: Mapped[str] = mapped_column(String(64), unique=True)
    source_row_id: Mapped[int | None] = evidence_row()
    mah_id: Mapped[int | None] = mapped_column(
        ForeignKey("crm_mahs.id", ondelete="SET NULL"), index=True
    )
    record_label: Mapped[str] = mapped_column(String(255))
    source_mah_name: Mapped[str] = mapped_column(String(255))
    declaration_year: Mapped[int] = mapped_column(Integer)
    packs_sold: Mapped[int | None] = mapped_column(BigInteger)
    status: Mapped[str | None] = mapped_column(String(80))
    local_data: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    __mapper_args__: ClassVar[dict] = {"version_id_col": version}


DOMAIN_TABLES.add("crm_declaration_drafts")


class CRMDeclarationDraft(Base):
    __tablename__ = "crm_declaration_drafts"
    __table_args__ = (UniqueConstraint("mah_id", "data_year", name="uq_declaration_draft_mah_year"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    mah_id: Mapped[int] = mapped_column(ForeignKey("crm_mahs.id"))
    data_year: Mapped[int] = mapped_column(Integer)
    base_fee: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    recipient_name: Mapped[str | None] = mapped_column(String(255))
    recipient_emails: Mapped[list[str]] = mapped_column(JSON, default=list)
    token_nonce: Mapped[str] = mapped_column(String(64))
    token_digest: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime)
    approved_by: Mapped[str | None] = mapped_column(String(254))


DOMAIN_TABLES.add("portal_list_preferences")


class PortalListPreference(Base):
    __tablename__ = "portal_list_preferences"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("portal_users.id", ondelete="CASCADE"), primary_key=True
    )
    view: Mapped[str] = mapped_column(String(40), primary_key=True)
    visible: Mapped[list[str]] = mapped_column(JSON)
    defaults: Mapped[dict[str, str]] = mapped_column(JSON)
    columns: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    column_order: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)


DOMAIN_TABLES.add("crm_list_views")


class CRMListView(Base):
    __tablename__ = "crm_list_views"
    __table_args__ = (UniqueConstraint("user_id", "directory", "name", name="uq_crm_view_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("portal_users.id", ondelete="CASCADE"), index=True)
    directory: Mapped[str] = mapped_column(String(40))
    name: Mapped[str] = mapped_column(String(80))
    config: Mapped[dict[str, Any]] = mapped_column(JSON)
    is_default: Mapped[int] = mapped_column(Integer, default=0)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    created_at: Mapped[datetime] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime)

    __mapper_args__: ClassVar[dict] = {"version_id_col": version}


DOMAIN_TABLES.update({'end_user_registrations', 'registration_events'})


class EndUserRegistration(Base):
    __tablename__ = 'end_user_registrations'
    id: Mapped[int] = mapped_column(primary_key=True)
    intake_id: Mapped[str] = mapped_column(String(36), unique=True)
    intake_revision: Mapped[int] = mapped_column(Integer)
    end_user_id: Mapped[int | None] = mapped_column(ForeignKey('crm_end_users.id', ondelete='SET NULL'))
    contact_id: Mapped[int | None] = mapped_column(ForeignKey('crm_contacts.id', ondelete='SET NULL'))
    confirmation_mail_status: Mapped[str] = mapped_column(String(30), default='unknown')
    submitted_email: Mapped[str] = mapped_column(String(254))
    submitted_at: Mapped[datetime] = mapped_column(DateTime)
    received_at: Mapped[datetime] = mapped_column(DateTime)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(30), default='awaiting_email')
    security_ciphertext: Mapped[str | None] = mapped_column(Text)
    security_expires_at: Mapped[datetime] = mapped_column(DateTime)
    reviewed_hash: Mapped[str | None] = mapped_column(String(64))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    reviewed_by: Mapped[str | None] = mapped_column(String(254))
    review_note: Mapped[str | None] = mapped_column(Text)
    nmvs_organisation_id: Mapped[str | None] = mapped_column(String(100))
    nmvs_created_at: Mapped[datetime | None] = mapped_column(DateTime)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default='1')
    __mapper_args__: ClassVar[dict] = {'version_id_col': version}


class RegistrationEvent(Base):
    __tablename__ = 'registration_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    registration_id: Mapped[int] = mapped_column(ForeignKey('end_user_registrations.id'), index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime)
    actor_user_id: Mapped[int | None] = mapped_column(Integer)
    actor: Mapped[str] = mapped_column(String(254))
    action: Mapped[str] = mapped_column(String(50))
    note: Mapped[str | None] = mapped_column(Text)


DOMAIN_TABLES.add("registration_receipts")


class RegistrationReceipt(ReceiptColumns, Base):
    """Internal-only durable registration receipt and confirmation outbox."""

    __tablename__ = "registration_receipts"


DOMAIN_TABLES.add("crm_deletion_events")


class CRMDeletionEvent(Base):
    """Minimal erasure evidence without copies of erased personal data."""
    __tablename__ = "crm_deletion_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    record_type: Mapped[str] = mapped_column(String(50))
    source_identity_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    record_id: Mapped[int] = mapped_column(Integer)
    actor_user_id: Mapped[int] = mapped_column(Integer)
    occurred_at: Mapped[datetime] = mapped_column(DateTime)


DOMAIN_TABLES.update({"alert_desk_grants", "alert_desk_events"})


class AlertDeskGrant(Base):
    __tablename__ = "alert_desk_grants"

    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("nmvs_exceptions.id"), index=True)
    organisation_id: Mapped[int | None] = mapped_column(ForeignKey("local_organisations.id"))
    location_id: Mapped[int | None] = mapped_column(ForeignKey("local_locations.id"))
    source_version: Mapped[str] = mapped_column(String(64))
    publication: Mapped[dict[str, Any]] = mapped_column(JSON)
    invite_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    session_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)


class AlertDeskEvent(Base):
    __tablename__ = "alert_desk_events"
    __table_args__ = (
        UniqueConstraint("grant_id", "submission_key", name="uq_alert_desk_submission"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    grant_id: Mapped[int] = mapped_column(ForeignKey("alert_desk_grants.id"))
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("portal_users.id"))
    kind: Mapped[str] = mapped_column(String(30))
    occurred_at: Mapped[datetime] = mapped_column(DateTime)
    submission_key: Mapped[str | None] = mapped_column(String(36))
    data: Mapped[dict[str, Any]] = mapped_column(JSON)


DOMAIN_TABLES.add("alert_desk_access")


class AlertDeskAccess(Base):
    __tablename__ = "alert_desk_access"
    __table_args__ = (
        UniqueConstraint("role", "crm_organisation_id", "contact_id", name="uq_alert_desk_access_scope"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    role: Mapped[str] = mapped_column(String(12))
    crm_organisation_id: Mapped[int] = mapped_column(Integer)
    contact_id: Mapped[int] = mapped_column(Integer)
    contact_version: Mapped[int] = mapped_column(Integer)
    scope_key: Mapped[str] = mapped_column(String(100))
    invited_by: Mapped[int] = mapped_column(ForeignKey("portal_users.id"))
    invited_at: Mapped[datetime] = mapped_column(DateTime)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)
    invite_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    invite_expires_at: Mapped[datetime] = mapped_column(DateTime)
    challenge_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    code_hash: Mapped[str | None] = mapped_column(String(64))
    code_expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    attempts_left: Mapped[int] = mapped_column(Integer)
    session_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    session_expires_at: Mapped[datetime | None] = mapped_column(DateTime)


DOMAIN_TABLES.add("alert_desk_export_attributions")


class AlertDeskExportAttribution(Base):
    __tablename__ = "alert_desk_export_attributions"
    __table_args__ = (
        UniqueConstraint("anchor_exception_id", name="uq_alert_desk_export_anchor"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    anchor_exception_id: Mapped[int] = mapped_column(ForeignKey("nmvs_exceptions.id"))
    end_user_id: Mapped[int] = mapped_column(ForeignKey("crm_end_users.id"), index=True)
    source_namespace: Mapped[str] = mapped_column(String(255))
    source_market: Mapped[str] = mapped_column(String(100))
    source_location_id: Mapped[str] = mapped_column(String(100))
    gtin14: Mapped[str] = mapped_column(String(14))
    batch: Mapped[str] = mapped_column(String(100))
    from_at: Mapped[datetime] = mapped_column(DateTime)
    until_at: Mapped[datetime] = mapped_column(DateTime)
    reason: Mapped[str] = mapped_column(Text)
    confirmed_at: Mapped[datetime] = mapped_column(DateTime)


DOMAIN_TABLES.add("alert_desk_case_updates")


class AlertDeskCaseUpdate(Base):
    __tablename__ = "alert_desk_case_updates"

    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("nmvs_exceptions.id"), index=True)
    source_version: Mapped[str] = mapped_column(String(64))
    end_user_event_id: Mapped[int | None] = mapped_column(ForeignKey("alert_desk_events.id"))
    actor_id: Mapped[int] = mapped_column(ForeignKey("portal_users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    pack_instruction: Mapped[str] = mapped_column(String(20))
    follow_up: Mapped[bool] = mapped_column(Boolean)
    concluded: Mapped[bool] = mapped_column(Boolean)
    note: Mapped[str] = mapped_column(Text)
    notification: Mapped[str] = mapped_column(String(120))


DOMAIN_TABLES.update({"alert_desk_settings", "alert_desk_response_requests"})


class AlertDeskSettings(Base):
    __tablename__ = "alert_desk_settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    response_days: Mapped[int] = mapped_column(Integer)
    hub_close_enabled: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    hub_poll_seconds: Mapped[int] = mapped_column(Integer, default=300, server_default="300")
    hub_policy_version: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    hub_lease_until: Mapped[datetime | None] = mapped_column(DateTime)


class AlertDeskResponseRequest(Base):
    __tablename__ = "alert_desk_response_requests"
    __table_args__ = (
        Index("ix_alert_desk_response_case_role", "exception_id", "role", "source_version"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("nmvs_exceptions.id"))
    role: Mapped[str] = mapped_column(String(12))
    crm_organisation_id: Mapped[int] = mapped_column(Integer)
    source_version: Mapped[str] = mapped_column(String(64))
    after_event_id: Mapped[int] = mapped_column(Integer)
    actor_id: Mapped[int] = mapped_column(ForeignKey("portal_users.id"))
    requested_at: Mapped[datetime] = mapped_column(DateTime)
    due_on: Mapped[date] = mapped_column(Date)
    reminded_on: Mapped[date | None] = mapped_column(Date)


DOMAIN_TABLES.add("portal_csv_exports")


class PortalCsvExport(Base):
    """Receipt for CSV/Excel bytes generated from an authorised browser table view."""

    __tablename__ = "portal_csv_exports"
    __table_args__ = (
        Index("ix_portal_csv_exports_actor_created", "actor_id", "created_at"),
        CheckConstraint("row_count >= 0", name="ck_portal_csv_export_rows"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("portal_users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    source_path: Mapped[str] = mapped_column(String(500))
    table_key: Mapped[str] = mapped_column(String(100))
    columns: Mapped[list] = mapped_column(JSON)
    view_hash: Mapped[str] = mapped_column(String(64))
    row_count: Mapped[int] = mapped_column(Integer)
    byte_count: Mapped[int] = mapped_column(BigInteger)
    file_sha256: Mapped[str] = mapped_column(String(64))
    file_format: Mapped[str] = mapped_column(String(8), default="csv", server_default="csv")


DOMAIN_TABLES.update(
    {
        "crm_it_supplier_identities",
        "crm_contact_organisation_links",
        "crm_contact_link_events",
    }
)


class CRMITSupplierIdentity(Base):
    """Stable Operations identity for a supplier represented by successive source rows."""

    __tablename__ = "crm_it_supplier_identities"
    id: Mapped[int] = mapped_column(primary_key=True)
    source_key: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(Text)
    source_row_id: Mapped[int | None] = evidence_row()
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")


class CRMContactOrganisationLink(Base):
    """General affiliation; organisational SPOC/Alert assignments remain separate roles."""

    __tablename__ = "crm_contact_organisation_links"
    __table_args__ = (
        CheckConstraint(
            "(mah_id IS NOT NULL AND end_user_id IS NULL AND supplier_id IS NULL) OR (mah_id IS NULL AND end_user_id IS NOT NULL AND supplier_id IS NULL) OR (mah_id IS NULL AND end_user_id IS NULL AND supplier_id IS NOT NULL)",
            name="ck_contact_link_one_target",
        ),
        UniqueConstraint("contact_id", "mah_id", name="uq_contact_link_mah"),
        UniqueConstraint("contact_id", "end_user_id", name="uq_contact_link_end_user"),
        UniqueConstraint("contact_id", "supplier_id", name="uq_contact_link_supplier"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    contact_id: Mapped[int] = mapped_column(
        ForeignKey("crm_contacts.id", ondelete="CASCADE"), index=True
    )
    mah_id: Mapped[int | None] = mapped_column(
        ForeignKey("crm_mahs.id", ondelete="CASCADE")
    )
    end_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("crm_end_users.id", ondelete="CASCADE")
    )
    supplier_id: Mapped[int | None] = mapped_column(
        ForeignKey("crm_it_supplier_identities.id", ondelete="CASCADE")
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    supplier_spoc: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="0"
    )
    origin: Mapped[str] = mapped_column(String(20))
    source_row_id: Mapped[int | None] = evidence_row()
    created_at: Mapped[datetime] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime)


class CRMContactLinkEvent(Base):
    __tablename__ = "crm_contact_link_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    contact_id: Mapped[int] = mapped_column(Integer, index=True)
    target_type: Mapped[str] = mapped_column(String(20))
    target_id: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(40))
    actor_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("portal_users.id", ondelete="SET NULL")
    )
    occurred_at: Mapped[datetime] = mapped_column(DateTime)


DOMAIN_TABLES.update({'alert_desk_comment_templates', 'alert_desk_comment_template_events'})


class AlertDeskCommentTemplate(Base):
    __tablename__ = 'alert_desk_comment_templates'
    __table_args__ = (UniqueConstraint('contact_id', 'role', 'crm_organisation_id', 'name_key', name='uq_comment_template_owner_name'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    contact_id: Mapped[int] = mapped_column(ForeignKey('crm_contacts.id'))
    role: Mapped[str] = mapped_column(String(12))
    crm_organisation_id: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(80))
    name_key: Mapped[str | None] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(Text)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default='1')
    created_at: Mapped[datetime] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    __mapper_args__: ClassVar[dict] = {'version_id_col': version}


class AlertDeskCommentTemplateEvent(Base):
    __tablename__ = 'alert_desk_comment_template_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey('alert_desk_comment_templates.id'))
    access_id: Mapped[int] = mapped_column(ForeignKey('alert_desk_access.id'))
    exception_id: Mapped[int] = mapped_column(ForeignKey('nmvs_exceptions.id'))
    action: Mapped[str] = mapped_column(String(12))
    occurred_at: Mapped[datetime] = mapped_column(DateTime)
    data: Mapped[dict[str, Any]] = mapped_column(JSON)


DOMAIN_TABLES.add("alert_desk_mail_deliveries")


class AlertDeskMailDelivery(Base):
    __tablename__ = "alert_desk_mail_deliveries"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    recipient: Mapped[str] = mapped_column(String(254))
    kind: Mapped[str] = mapped_column(String(80))
    template_id: Mapped[str] = mapped_column(String(70))
    fingerprint: Mapped[str] = mapped_column(String(64))
    attempted_at: Mapped[datetime] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(12))
    http_status: Mapped[int | None] = mapped_column(Integer)
    provider_id: Mapped[str | None] = mapped_column(String(200))


DOMAIN_TABLES.update({"alert_desk_login_tokens", "alert_desk_participant_sessions", "alert_desk_participant_passkeys", "alert_desk_login_throttles", "alert_desk_auth_events"})


class AlertDeskLoginToken(Base):
    __tablename__ = "alert_desk_login_tokens"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    kind: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    data: Mapped[dict[str, Any]] = mapped_column(JSON)


class AlertDeskParticipantSession(Base):
    __tablename__ = "alert_desk_participant_sessions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    access_id: Mapped[int] = mapped_column(ForeignKey("alert_desk_access.id"), index=True)
    binding: Mapped[str] = mapped_column(String(64))
    purpose: Mapped[str] = mapped_column(String(12), default="legacy", server_default="legacy")
    created_at: Mapped[datetime] = mapped_column(DateTime)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)


class AlertDeskParticipantPasskey(Base):
    __tablename__ = "alert_desk_participant_passkeys"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    access_id: Mapped[int] = mapped_column(ForeignKey("alert_desk_access.id"), index=True)
    binding: Mapped[str] = mapped_column(String(64))
    credential_id: Mapped[str] = mapped_column(Text)
    public_key: Mapped[str] = mapped_column(Text)
    sign_count: Mapped[int] = mapped_column(BigInteger)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)


class AlertDeskLoginThrottle(Base):
    __tablename__ = "alert_desk_login_throttles"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    attempts: Mapped[int] = mapped_column(Integer)


class AlertDeskAuthEvent(Base):
    __tablename__ = "alert_desk_auth_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    access_id: Mapped[int | None] = mapped_column(ForeignKey("alert_desk_access.id"))
    occurred_at: Mapped[datetime] = mapped_column(DateTime)
    kind: Mapped[str] = mapped_column(String(40))
    data: Mapped[dict[str, Any]] = mapped_column(JSON)


DOMAIN_TABLES.add("alert_desk_attachments")


class AlertDeskAttachment(Base):
    __tablename__ = "alert_desk_attachments"
    __table_args__ = (UniqueConstraint("access_id", "submission_key", name="uq_alert_desk_attachment_submission"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int] = mapped_column(ForeignKey("nmvs_exceptions.id"), index=True)
    source_version: Mapped[str] = mapped_column(String(64))
    access_id: Mapped[int] = mapped_column(ForeignKey("alert_desk_access.id"))
    contact_version: Mapped[int] = mapped_column(Integer)
    role: Mapped[str] = mapped_column(String(20))
    crm_organisation_id: Mapped[int] = mapped_column(Integer)
    submission_key: Mapped[str] = mapped_column(String(36))
    filename: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(40))
    byte_count: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    content: Mapped[bytes] = mapped_column(LargeBinary().with_variant(MEDIUMBLOB(), "mysql"), deferred=True)


DOMAIN_TABLES.add("ams_hub_observations")


class AMSHubObservation(Base):
    __tablename__ = "ams_hub_observations"
    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int | None] = mapped_column(ForeignKey("nmvs_exceptions.id"), index=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    source_version: Mapped[str] = mapped_column(String(64))
    environment: Mapped[str] = mapped_column(String(12))
    state: Mapped[str] = mapped_column(String(20))
    data: Mapped[dict[str, Any]] = mapped_column(JSON)

# Separate EMVO reference snapshots, with no CRM/authentication foreign keys.
from app.domain.obp_reports.models import TABLES as OBP_REPORT_TABLES  # noqa: E402
from app.domain.obp_reports.models import OBPReportDraft, OBPReportReceipt, OBPReportSnapshot  # noqa: E402,F401
DOMAIN_TABLES.update(OBP_REPORT_TABLES)
