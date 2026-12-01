from sqlalchemy.dialects import mysql

from app.core.db.models import Base


def test_integration_foundation_metadata_contains_only_approved_tables() -> None:
    assert set(Base.metadata.tables) == {
        "ams_hub_observations",
        "obp_report_snapshots",
        "obp_report_drafts",
        "obp_report_receipts",
        "integration_jobs",
        "acquired_artifacts",
        "artifact_contents",
        "processing_runs",
        "staging_datasets",
        "staging_rows",
        "import_schedules",
        "import_executions",
        "import_mutexes",
        "products", "product_source_records", "product_versions", "batches",
        "sai_holders", "sai_preparations", "sai_packages", "product_reference_matches",
        "mapping_runs", "current_publications",
        "participant_mapping_runs", "participant_publications", "local_organisations", "local_locations",
        "activity_publications", "activity_days", "activity_facts",
        "exception_publications", "nmvs_exceptions", "exception_revisions",
        "pack_audit_reports", "pack_audit_requests",
        "upload_reports", "upload_requests",
        "exception_reviews", "exception_review_events", "intelligence_rule_revisions", "intelligence_rule_progress", "exception_rules", "exception_rule_revisions", "crm_mahs", "crm_contacts", "end_user_import_reviews", "crm_end_users",
        "portal_users", "portal_passkeys", "portal_auth_tokens", "portal_list_preferences", "crm_list_views",
        "crm_agreements", "crm_agreement_exclusions", "crm_agreement_mah_links", "crm_mah_transfers", "crm_self_declarations", "crm_declaration_drafts",
        "end_user_registrations", "registration_events", "registration_receipts", "crm_deletion_events",
        "alert_desk_grants", "alert_desk_events", "alert_desk_access", "alert_desk_export_attributions", "alert_desk_case_updates",
        "manual_import_requests", "manual_import_attempts", "scheduler_heartbeats", "crm_record_notes",
        "alert_desk_comment_templates", "alert_desk_comment_template_events", "alert_desk_mail_deliveries", "alert_desk_login_tokens", "alert_desk_participant_sessions", "alert_desk_participant_passkeys", "alert_desk_login_throttles", "alert_desk_auth_events",
        "alert_desk_attachments", "alert_desk_settings", "alert_desk_response_requests", "portal_csv_exports", "crm_it_supplier_identities", "crm_contact_organisation_links", "crm_contact_link_events",
    }


def test_artifact_uses_longblob_and_staging_rows_do_not_store_raw_csv_lines() -> None:
    artifact = Base.metadata.tables["artifact_contents"]
    staging_row = Base.metadata.tables["staging_rows"]

    assert isinstance(artifact.c.artifact_bytes.type.dialect_impl(mysql.dialect()), mysql.LONGBLOB)
    assert "raw_csv_line" not in staging_row.c
