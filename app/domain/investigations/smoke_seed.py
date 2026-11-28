"""Additive, repeat-safe synthetic data. Caller owns the transaction; no mail/API IO."""

import hashlib
import json
from datetime import timedelta

from sqlalchemy import select

from app.core.db.models import (
    AcquiredArtifact,
    ArtifactContent,
    IntegrationJob,
    ProcessingRun,
)
from app.domain.investigations import pilot, smoke
from app.domain.mapping import key
from app.domain.models import (
    CRMContact,
    CRMContactOrganisationLink,
    CRMEndUser,
    CRMMah,
    ExceptionPublication,
    LocalLocation,
    LocalOrganisation,
    MappingRun,
    NMVSException,
    ParticipantMappingRun,
    PortalUser,
    Product,
    ProductSourceRecord,
)

NS = smoke.NAMESPACE
PRODUCTS = (
    ("EMS-SMOKE-ALPHA", "EMS Demo Product Alpha [SMOKE]"),
    ("EMS-SMOKE-BETA", "EMS Demo Product Beta [SMOKE]"),
    ("EMS-SMOKE-GAMMA", "EMS Demo Product Gamma [SMOKE]"),
)
# reference, error, product index, market, requesting location, organisation
CASES = (
    ("SMOKE-EMS-A2-01", "A2", 0, "CH", "SMOKE-SWIFT-01", "SMOKE-SWIFT"),
    ("SMOKE-EMS-A2-02", "A2", 0, "CH", "SMOKE-SWIFT-01", "SMOKE-SWIFT"),
    ("SMOKE-EMS-A3-01", "A3", 1, "CH", "SMOKE-SWIFT-02", "SMOKE-SWIFT"),
    ("SMOKE-EMS-A3-CONTROL", "A3", 1, "CH", "SMOKE-CONTROL-01", "SMOKE-CONTROL"),
    ("SMOKE-EMS-A7-01", "A7", 1, "CH", "SMOKE-SWIFT-01", "SMOKE-SWIFT"),
    ("SMOKE-EMS-A24-01", "A24", 2, "CH", "SMOKE-SWIFT-02", "SMOKE-SWIFT"),
    ("SMOKE-EMS-A24-FOREIGN", "A24", 2, "DE", "SMOKE-FOREIGN-01", None),
    ("SMOKE-EMS-A52-01", "A52", 2, "CH", "SMOKE-SWIFT-01", "SMOKE-SWIFT"),
)


def summary(session):
    mah = session.scalar(
        select(CRMMah).where(CRMMah.airtable_id == "prod-smoke:mah:v1")
    )
    pharmacy = session.scalar(
        select(CRMEndUser).where(
            CRMEndUser.profile["smoke_key"].as_string() == "prod-smoke:end-user:v1"
        )
    )
    products = session.scalars(
        select(ProductSourceRecord).where(ProductSourceRecord.source_namespace == NS)
    ).all()
    records = session.scalars(
        select(NMVSException)
        .where(NMVSException.source_namespace == NS)
        .order_by(NMVSException.id)
    ).all()
    return {
        "namespace": NS,
        "mah_id": mah.id if mah else None,
        "end_user_id": pharmacy.id if pharmacy else None,
        "products": [
            {"id": p.id, "code": p.source_code, "name": p.evidence["name"]}
            for p in products
        ],
        "exceptions": [
            {"id": r.id, "alert": r.unique_alert_id, "code": r.error_code}
            for r in records
        ],
    }


def create(session, *, actor_id, mah_email, end_user_email):
    actor = session.get(PortalUser, actor_id)
    if not actor or actor.disabled_at or not (actor.is_admin or actor.is_nmvo):
        raise ValueError("An existing active NMVO actor is required.")
    if (
        mah_email != "reinhold.sojer@smvo.ch"
        or end_user_email != "nicolas.florin@smvo.ch"
    ):
        raise ValueError("Use the two explicitly selected smoke-test recipients.")
    publication_key = key(NS, "exceptions-v1")
    existing = session.scalar(
        select(ExceptionPublication).where(
            ExceptionPublication.input_key == publication_key
        )
    )
    if existing:
        result = summary(session)
        if len(result["products"]) != 3 or len(result["exceptions"]) != 8:
            raise ValueError(
                "Incomplete smoke data requires review; do not reset findings."
            )
        mah = session.get(CRMMah, result["mah_id"])
        pharmacy = session.get(CRMEndUser, result["end_user_id"])
        for org, email in [(mah, mah_email), (pharmacy, end_user_email)]:
            if not org or not smoke.is_organisation(org):
                raise ValueError(
                    "Smoke organisation identity changed; preserve it for review."
                )
            contacts = (org.profile or {}).get("alert_contact_ids", [])
            if (
                len(contacts) != 1
                or session.get(CRMContact, contacts[0]).profile.get("email") != email
            ):
                raise ValueError(
                    "Smoke contact assignment changed; do not overwrite it."
                )
        return {**result, "created": False}
    if session.scalar(
        select(NMVSException.id).where(NMVSException.source_namespace == NS).limit(1)
    ):
        raise ValueError("Unrecognised existing smoke data; no automatic replacement.")
    now = pilot.now()

    def add(model, **values):
        row = model(**values)
        session.add(row)
        session.flush()
        return row

    payload = {
        "namespace": NS,
        smoke.MARKER: True,
        "actor_id": actor_id,
        "products": PRODUCTS,
        "cases": CASES,
        "recipients": {"mah": mah_email, "end_user": end_user_email},
    }
    raw = json.dumps(payload, sort_keys=True).encode()
    source = {
        "source_name": "SMVS synthetic smoke",
        "channel_name": "Owner-authorised fixture",
        "report_type": "Synthetic smoke data",
    }
    job = add(IntegrationJob, **source, status="succeeded", created_at=now)
    content = add(
        ArtifactContent,
        sha256=hashlib.sha256(raw).hexdigest(),
        content_length=len(raw),
        artifact_bytes=raw,
        created_at=now,
    )
    artifact = add(
        AcquiredArtifact,
        **source,
        integration_job_id=job.id,
        content_id=content.id,
        report_metadata={smoke.MARKER: True, "namespace": NS},
        received_at=now,
        processing_status="staged",
        created_at=now,
    )
    run = add(
        ProcessingRun,
        artifact_id=artifact.id,
        run_type="synthetic-smoke",
        parser_version="smoke-v1",
        transform_version="smoke-v1",
        status="succeeded",
        started_at=now,
    )
    mapping = add(
        MappingRun,
        input_key=key(NS, "mapping"),
        snapshot_run_id=run.id,
        sai_run_id=run.id,
        source_namespace=NS,
        mapping_version="synthetic-smoke-v1",
        status="succeeded",
        started_at=now,
    )
    participants = add(
        ParticipantMappingRun,
        input_key=key(NS, "participants"),
        snapshot_run_id=run.id,
        source_namespace=NS,
        mapping_version="synthetic-smoke-v1",
        status="succeeded",
        started_at=now,
    )
    common = {smoke.MARKER: True, "smoke_namespace": NS, "not_sai_or_nmvs": True}
    contacts = []
    for role, email in [("mah", mah_email), ("end-user", end_user_email)]:
        contacts.append(
            add(
                CRMContact,
                airtable_id=f"prod-smoke:contact:{role}:v1",
                label=f"Smoke test {role} contact",
                profile={**common, "email": email},
            )
        )
    mah = add(
        CRMMah,
        airtable_id="prod-smoke:mah:v1",
        name="Effective Medicines Switzerland [SMOKE]",
        gln="SMOKE-EMS-20261128",
        contract_status="unknown",
        profile={**common, "alert_contact_ids": [contacts[0].id]},
        created_at=now,
        updated_at=now,
    )
    local = []
    for identity, label in [
        ("SMOKE-SWIFT", "Swift Pharmacy [SMOKE]"),
        ("SMOKE-CONTROL", "Unrelated control organisation [SMOKE]"),
    ]:
        local.append(
            add(
                LocalOrganisation,
                source_key=key(NS, identity),
                source_namespace=NS,
                source_organisation_id=identity,
                organisation_name=label,
                is_observed=1,
                last_participant_run_id=participants.id,
                evidence=common,
            )
        )
    pharmacy = add(
        CRMEndUser,
        name="Swift Pharmacy [SMOKE]",
        organisation_id=local[0].id,
        profile={
            **common,
            "smoke_key": "prod-smoke:end-user:v1",
            "country": "Switzerland",
            "alert_contact_ids": [contacts[1].id],
        },
    )
    for contact, target in [
        (contacts[0], {"mah_id": mah.id}),
        (contacts[1], {"end_user_id": pharmacy.id}),
    ]:
        add(
            CRMContactOrganisationLink,
            contact_id=contact.id,
            **target,
            is_active=True,
            supplier_spoc=False,
            origin="prod-smoke",
            created_at=now,
            updated_at=now,
        )
    for location, org in [
        ("SMOKE-SWIFT-01", local[0]),
        ("SMOKE-SWIFT-02", local[0]),
        ("SMOKE-CONTROL-01", local[1]),
    ]:
        add(
            LocalLocation,
            source_key=key(NS, location),
            source_namespace=NS,
            source_location_id=location,
            source_organisation_id=org.source_organisation_id,
            organisation_id=org.id,
            organisation_link_status="matched",
            location_name=location + " [SMOKE]",
            is_observed=1,
            last_participant_run_id=participants.id,
            evidence=common,
        )
    for code, name in PRODUCTS:
        canonical = add(
            Product,
            identity_key=key(NS, "SMOKE", code),
            gtin14=None,
            first_observed_at=now,
        )
        add(
            ProductSourceRecord,
            source_key=key(NS, "SMOKE", code),
            product_id=canonical.id,
            source_namespace=NS,
            code_scheme="SMOKE",
            source_code=code,
            reported_version_text="synthetic-smoke-v1",
            product_state="SYNTHETIC",
            is_observed=1,
            last_mapping_run_id=mapping.id,
            evidence={**common, "name": name, "smoke_mah_id": mah.id},
        )
    publication = add(
        ExceptionPublication,
        input_key=publication_key,
        processing_run_id=run.id,
        source_namespace=NS,
        mapping_version="synthetic-smoke-v1",
        period_start=now,
        period_end=now + timedelta(seconds=1),
        query_started_at=now,
        captured_at=now,
        published_at=now,
        statistics={**common, "actor_id": actor_id, "exceptions": 8, "products": 3},
    )
    for index, (
        alert,
        code,
        product_index,
        market,
        location,
        organisation,
    ) in enumerate(CASES):
        evidence = {
            **common,
            "attemptedOperation": "SUPPLIED" if code in {"A7", "A24"} else "VERIFIED",
            "providedExpiryDate": "2028-01-31",
            "storedExpiryDate": "2029-01-31",
            "packLastUpdateMarket": "CH",
            "smoke_scenario": alert,
        }
        add(
            NMVSException,
            alert_key=key(NS, alert),
            source_namespace=NS,
            unique_alert_id=alert,
            alert_at=now,
            timestamp_status="valid",
            error_code=code,
            error_message="Synthetic smoke-test exception",
            product_code_scheme="SMOKE",
            product_code=PRODUCTS[product_index][0],
            gtin14=None,
            serial_number=f"SMOKE-SERIAL-{index + 1:04}",
            provided_batch=f"SMOKE-LOT-{product_index + 1}",
            organisation_id=organisation,
            source_location_id=location,
            last_update_location_id="SMOKE-SWIFT-01"
            if market == "DE"
            else "SMOKE-CONTROL-01",
            source_market=market,
            business_process="Synthetic smoke test",
            is_intermarket=int(market != "CH"),
            payload_hash=key(NS, alert, "v1"),
            selection_time=now,
            first_observed_at=now,
            last_observed_at=now,
            last_publication_id=publication.id,
            evidence=evidence,
        )
    session.flush()
    return {**summary(session), "created": True}
