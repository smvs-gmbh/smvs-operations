"""CRM membership and organisation-wide pilot access."""

import hmac
import secrets
from datetime import timedelta

from sqlalchemy import func, or_, select

from app.domain.investigations import audience, pilot, rca, smoke
from app.domain.models import (
    AlertDeskAccess,
    AlertDeskEvent,
    AlertDeskExportAttribution,
    AlertDeskGrant,
    AlertDeskResponseRequest,
    CRMContact,
    CRMEndUser,
    CRMMah,
    CurrentPublication,
    LocalLocation,
    LocalOrganisation,
    NMVSException,
    ProductSourceRecord,
    SAIHolder,
    SAIPackage,
    SAIPreparation,
)

DIRECTORIES = {"end_user": CRMEndUser, "mah": CRMMah}
PAGE_SIZE = 50


def scope_key(role, crm):
    return str(crm.organisation_id or "") if role == "end_user" else (crm.gln or "")


def membership(session, access):
    model = DIRECTORIES[access.role]
    crm = session.get(model, access.crm_organisation_id)
    contact = session.get(CRMContact, access.contact_id)
    if (
        crm
        and not crm.archived_at
        and contact
        and not contact.archived_at
        and contact.version == access.contact_version
        and scope_key(access.role, crm) == access.scope_key
        and contact.id in (crm.profile or {}).get("alert_contact_ids", [])
    ):
        email = (contact.profile or {}).get("email")
        if audience.deliverable(email):
            return crm, email
    return None


def issue(session, role, organisation, contact, actor_id):
    grant = session.scalar(
        select(AlertDeskAccess)
        .where(
            AlertDeskAccess.role == role,
            AlertDeskAccess.crm_organisation_id == organisation.id,
            AlertDeskAccess.contact_id == contact.id,
        )
        .with_for_update()
    )
    now = pilot.now()
    if (
        grant
        and grant.contact_version == contact.version
        and grant.scope_key == scope_key(role, organisation)
        and not grant.revoked_at
        and (
            grant.sent_at
            or (grant.invite_hash and grant.invite_expires_at > now)
            or (
                grant.session_hash
                and grant.session_expires_at
                and grant.session_expires_at > now
            )
        )
    ):
        return None
    token = secrets.token_urlsafe(32)
    if not grant:
        grant = AlertDeskAccess(
            role=role, crm_organisation_id=organisation.id, contact_id=contact.id
        )
        session.add(grant)
    grant.contact_version = contact.version
    grant.scope_key = scope_key(role, organisation)
    grant.invited_by = actor_id
    grant.invited_at = now
    grant.sent_at = grant.accepted_at = grant.revoked_at = None
    grant.invite_hash = pilot.digest(token)
    grant.invite_expires_at = now + timedelta(hours=24)
    grant.challenge_hash = grant.code_hash = grant.code_expires_at = None
    grant.session_hash = grant.session_expires_at = None
    grant.attempts_left = 0
    session.flush()
    return grant, token


def lookup(session, column, token, *, lock=False):
    statement = select(AlertDeskAccess).where(column == pilot.digest(token))
    grant = session.scalar(statement.with_for_update() if lock else statement)
    if not grant or grant.revoked_at or not grant.sent_at:
        return None
    linked = membership(session, grant)
    return (grant, *linked) if linked else None


def code_hash(secret, challenge, code):
    return hmac.digest(
        secret.encode(), f"alert-desk:{challenge}:{code}".encode(), "sha256"
    ).hex()


MAH_ROUTINE_CODES = ("A2", "A3", "A52")
MAH_CONDITIONAL_CODES = ("A7", "A24", "A68")


def mah_request_condition(organisation_id):
    return (
        select(AlertDeskResponseRequest.id)
        .where(
            AlertDeskResponseRequest.exception_id == NMVSException.id,
            AlertDeskResponseRequest.source_version == NMVSException.payload_hash,
            AlertDeskResponseRequest.role == "mah",
            AlertDeskResponseRequest.crm_organisation_id == organisation_id,
        )
        .correlate(NMVSException)
        .exists()
    )


def mah_own_cause_condition(organisation_id):
    from app.domain.investigations.case_updates import finding_events

    return (
        finding_events("mah", organisation_id)
        .where(
            or_(
                AlertDeskEvent.data["own_cause"].as_boolean().is_(True),
                AlertDeskEvent.data["finding"]
                .as_string()
                .in_(("on_my_side", "procedural", "technical", "other")),
            )
        )
        .exists()
    )


def cases(session, role, crm, namespace, *, include_unrequested=False):
    synthetic = smoke.is_organisation(crm)
    if synthetic:
        namespace = smoke.NAMESPACE
    statement = select(NMVSException).where(NMVSException.source_namespace == namespace)
    if namespace == smoke.NAMESPACE:
        if not synthetic:
            return statement.where(False)
        statement = statement.where(
            NMVSException.evidence[smoke.MARKER].as_boolean().is_(True)
        )
    if role == "end_user":
        org = (
            session.get(LocalOrganisation, crm.organisation_id)
            if crm.organisation_id
            else None
        )
        if not org or not org.is_observed or org.source_namespace != namespace:
            return statement.where(False)
        # Only the requesting location establishes End User ownership. Earlier
        # pack actions, product ownership and reviewed export cohorts cannot grant it.
        locations = (
            select(LocalLocation.source_location_id)
            .where(
                LocalLocation.source_namespace == namespace,
                LocalLocation.is_observed == 1,
                LocalLocation.source_location_id.is_not(None),
                LocalLocation.source_location_id != "",
            )
            .group_by(LocalLocation.source_location_id)
            .having(
                func.count() == 1, func.max(LocalLocation.organisation_id) == org.id
            )
        )
        return statement.where(
            NMVSException.source_market.in_(("CH", "LI")),
            NMVSException.source_location_id.in_(locations),
            or_(
                NMVSException.organisation_id.is_(None),
                NMVSException.organisation_id == "",
                NMVSException.organisation_id == org.source_organisation_id,
            ),
        )
    if synthetic:
        products = select(ProductSourceRecord.source_code).where(
            ProductSourceRecord.source_namespace == smoke.NAMESPACE,
            ProductSourceRecord.code_scheme == "SMOKE",
            ProductSourceRecord.is_observed == 1,
            ProductSourceRecord.evidence[smoke.MARKER].as_boolean().is_(True),
            ProductSourceRecord.evidence["smoke_mah_id"].as_integer() == crm.id,
        )
        if not include_unrequested:
            statement = statement.where(
                or_(
                    NMVSException.error_code.in_(MAH_ROUTINE_CODES),
                    NMVSException.error_code.in_(MAH_CONDITIONAL_CODES)
                    & or_(
                        mah_request_condition(crm.id),
                        mah_own_cause_condition(crm.id),
                    ),
                )
            )
        return statement.where(
            NMVSException.product_code_scheme == "SMOKE",
            NMVSException.product_code.in_(products),
            NMVSException.source_market != "LI",
        )
    publication = session.get(CurrentPublication, "product-batch")
    if not publication or publication.source_namespace != namespace or not crm.gln:
        return statement.where(False)
    same_gln = session.scalar(
        select(func.count())
        .select_from(CRMMah)
        .where(CRMMah.gln == crm.gln, CRMMah.archived_at.is_(None))
    )
    if same_gln != 1:
        return statement.where(False)
    packages = (
        select(SAIPackage.gtin14)
        .select_from(SAIPackage)
        .outerjoin(SAIPreparation, SAIPackage.preparation_id == SAIPreparation.id)
        .outerjoin(SAIHolder, SAIPreparation.holder_id == SAIHolder.id)
        .where(
            SAIPackage.is_observed == 1,
            SAIPackage.last_mapping_run_id == publication.mapping_run_id,
        )
        .group_by(SAIPackage.gtin14)
        .having(
            func.count() == 1,
            func.max(SAIHolder.gln) == crm.gln,
            func.max(SAIHolder.is_observed) == 1,
        )
    )
    if not include_unrequested:
        statement = statement.where(
            or_(
                NMVSException.error_code.in_(MAH_ROUTINE_CODES),
                NMVSException.error_code.in_(MAH_CONDITIONAL_CODES)
                & or_(
                    mah_request_condition(crm.id),
                    mah_own_cause_condition(crm.id),
                ),
            )
        )
    return statement.where(
        NMVSException.gtin14.in_(packages),
        or_(NMVSException.source_market.is_(None), NMVSException.source_market != "LI"),
    )


def export_cohort(session, record, *, end_user_id=None, lock=False):
    if (
        record.error_code != "A7"
        or record.organisation_id is not None
        or record.business_process != "National System Intermarket"
        or (record.evidence or {}).get("attemptedOperation") != "EXPORTED"
        or not record.alert_at
    ):
        return None
    attribution = AlertDeskExportAttribution
    query = select(attribution).where(
        attribution.source_namespace == record.source_namespace,
        attribution.source_market == record.source_market,
        attribution.source_location_id == record.source_location_id,
        attribution.gtin14 == record.gtin14,
        attribution.batch == record.provided_batch,
        record.alert_at >= attribution.from_at,
        record.alert_at < attribution.until_at,
    )
    if end_user_id is not None:
        query = query.where(attribution.end_user_id == end_user_id)
    query = query.order_by(attribution.id).limit(2)
    cohorts = session.scalars(query.with_for_update() if lock else query).all()
    return cohorts[0] if len(cohorts) == 1 else None


def batch_targets(session, role, crm, record, *, lock=False):
    """Return pending alerts with the same actionable batch context."""
    query = cases(session, role, crm, record.source_namespace).where(
        NMVSException.id != record.id,
        NMVSException.error_code == record.error_code,
        ~rca.closed_condition(),
    )
    if record.error_code == "A2":
        operation = (record.evidence or {}).get("attemptedOperation")
        if not (
            record.source_market in {"CH", "LI"}
            and (record.source_market != "LI" or role == "end_user")
            and record.is_intermarket in {0, 1}
            and record.organisation_id
            and record.source_location_id
            and record.gtin14
            and record.provided_batch
            and operation
        ):
            return []
        query = query.where(
            NMVSException.source_market == record.source_market,
            NMVSException.organisation_id == record.organisation_id,
            NMVSException.source_location_id == record.source_location_id,
            NMVSException.gtin14 == record.gtin14,
            NMVSException.provided_batch == record.provided_batch,
            NMVSException.is_intermarket == record.is_intermarket,
            NMVSException.business_process == record.business_process,
            NMVSException.evidence["attemptedOperation"].as_string() == operation,
        )
    else:
        cohort = export_cohort(
            session,
            record,
            end_user_id=crm.id if role == "end_user" else None,
            lock=lock,
        )
        if not cohort:
            return []
        query = query.where(
            NMVSException.evidence["attemptedOperation"].as_string() == "EXPORTED",
            NMVSException.source_market == cohort.source_market,
            NMVSException.source_location_id == cohort.source_location_id,
            NMVSException.gtin14 == cohort.gtin14,
            NMVSException.provided_batch == cohort.batch,
            NMVSException.alert_at >= cohort.from_at,
            NMVSException.alert_at < cohort.until_at,
            NMVSException.organisation_id.is_(None),
            NMVSException.business_process == "National System Intermarket",
        )
    query = query.order_by(NMVSException.id)
    targets = session.scalars(query.with_for_update() if lock else query).all()
    if not targets:
        return []
    existing = (
        select(AlertDeskGrant.exception_id, AlertDeskEvent.data["finding"].as_string())
        .join(AlertDeskEvent, AlertDeskEvent.grant_id == AlertDeskGrant.id)
        .join(
            AlertDeskAccess,
            AlertDeskGrant.publication["organisation_access"].as_integer()
            == AlertDeskAccess.id,
        )
        .join(NMVSException, NMVSException.id == AlertDeskGrant.exception_id)
        .where(
            AlertDeskGrant.exception_id.in_([target.id for target in targets]),
            AlertDeskGrant.source_version == NMVSException.payload_hash,
            AlertDeskEvent.kind == "Findings submitted",
            AlertDeskAccess.role == role,
            AlertDeskAccess.crm_organisation_id == crm.id,
        )
        .order_by(AlertDeskEvent.id.desc())
    )
    latest = {}
    for identifier, finding in session.execute(
        existing.with_for_update() if lock else existing
    ):
        latest.setdefault(identifier, finding)
    return [
        target
        for target in targets
        if target.id not in latest or latest[target.id] == "investigating"
    ]


def batch_revision(records):
    return pilot.digest(
        "|".join(f"{record.id}:{record.payload_hash}" for record in records)
    )


def restart_onboarding(session, grant, secret, actor_id, reason, *, reset=False):
    """Operations-controlled rotation. Resend cannot remove an enrolled passkey."""
    from app.domain.investigations import participant_auth as auth
    from app.domain.models import (
        AlertDeskParticipantPasskey,
        AlertDeskParticipantSession,
    )

    linked = membership(session, grant)
    if not linked or grant.revoked_at:
        raise ValueError(
            "The CRM assignment or access changed. Review it before onboarding."
        )
    if not isinstance(reason, str) or not 10 <= len(reason.strip()) <= 1000:
        raise ValueError(
            "Record an identity-check/recovery reason of 10–1,000 characters."
        )
    keys = session.scalars(
        select(AlertDeskParticipantPasskey)
        .where(
            AlertDeskParticipantPasskey.access_id == grant.id,
            AlertDeskParticipantPasskey.revoked_at.is_(None),
        )
        .with_for_update()
    ).all()
    if keys and not reset:
        raise ValueError(
            "Passkeys already exist. Use Reset access after verifying the person's identity."
        )
    now = pilot.now()
    for row in session.scalars(
        select(AlertDeskParticipantSession)
        .where(AlertDeskParticipantSession.access_id == grant.id)
        .with_for_update()
    ):
        row.revoked_at = now
    for key in keys:
        key.revoked_at = now
    token = secrets.token_urlsafe(32)
    # Rotate binding even when a timestamp has coarse precision on the host.
    grant.invited_at = max(now, grant.invited_at + timedelta(seconds=1))
    grant.invited_by = actor_id
    grant.invite_hash = pilot.digest(token)
    grant.invite_expires_at = now + timedelta(hours=24)
    grant.accepted_at = grant.sent_at = None
    grant.session_hash = grant.session_expires_at = None
    grant.challenge_hash = grant.code_hash = grant.code_expires_at = None
    grant.attempts_left = 0
    auth.audit(
        session,
        "Access reset" if reset else "Onboarding reissued",
        grant,
        actor_id=actor_id,
        reason=reason.strip(),
        revoked_passkeys=len(keys),
    )
    return token, linked[1]
