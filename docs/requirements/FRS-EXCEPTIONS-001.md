# FRS-EXCEPTIONS-001 — Exceptions and Alert Desk

Status **Draft v0.11**, 2026-11-29. Owner SMVS GmbH. The
[traceability matrix](../validation/RTM-001.md) records implementation and test coverage.

Revision 0.2 specifies the implemented local URS-122 template behaviour and the
planned hosted TEST boundary under CHG-021. It does not approve the existing draft
or mark the TEST portability requirements implemented.

Revision 0.3 records the hosted TEST implementation in FRS-EXC-012 and its
remaining acceptance boundaries; approval is still open.

## FRS-EXC-001

Exceptions shall show the reported Alert identity and source values, distinguish
local Case status and provide search/filter navigation. Query completeness and
unknown values shall remain visible where relevant. Source market and
inter-market indication shall be treated as distinct observations.

## FRS-EXC-002

RCA shall link the retained Pack Audit Trail and upload evidence relevant to the
Alert. Retrieving a new report shall require an explicit, authorised action
for the appropriate scope. Evidence shall show missing or incomplete coverage.
Publish report content only when its identity matches the requested pack or scope.

## FRS-EXC-003

Alert Desk shall derive the scope of access from authorised invitations and
grants. Role, organisation and Case scope shall be checked on reads and writes.
Expired or revoked access shall be refused. Apply explicit evidence and
message visibility rules and keep internal review evidence in Operations.

URS-123 / CHG-022: End User scope requires the requesting `source_location_id`
to match a currently observed, unambiguously assigned Location of the current
CRM-linked organisation in the same namespace and local source-market context.
Refuse an explicitly conflicting source Organisation ID. Missing source Location
IDs have no organisation-only fallback. Prior pack-update Locations and reviewed
export attributions do not grant access. Central scope selection shall apply to
case lists, direct views/templates, findings/batches and request/reminder routing;
current assignment changes invalidate access without deleting retained evidence.
MAH and internal NMVO visibility use their own roles and remain separate.

## FRS-EXC-004

Alert Desk shall retain attributed Findings and amendments. A batch update
shall apply to the eligible Alerts within the confirmed scope and record the
Alert IDs and role. RCA shall show the current Finding per role, together with
the submitted CAPA status when supplied, separately from the NMVO assessment.

CHG-030 B: For guided MAH upload findings, explain why an outcome is disabled
and the next required upload check beside the finding selection. A2 requires
confirmed batch upload for not_my_side; A3/A52/A68 additionally require accepted
serial upload. An own-side issue precludes that outcome. Keep the existing
server-side validation, explicit participant choice and amendment audit unchanged.

## FRS-EXC-005

Authorised staff shall record local Case status, cause attribution, decision
basis and optional notes. Resolve and Reopen shall reject stale reviews and
invalid scope. Batch closure shall require an explicit selection and produce
auditable per-Alert decisions. Follow-up and source revisions shall remain
traceable.

## FRS-EXC-006

Local routing and closure shall respect the documented SMVS procedure. For a
foreign-led case involving a Swiss pack, support the responsible foreign NMVO
and restrict local formal closure accordingly. For EU packs scanned in
Liechtenstein, scope the participant investigation to the End User. Represent
uncertain jurisdiction for review where available facts are insufficient.

## FRS-EXC-007

Track the response request and due date separately per applicable role. Show
Waiting for, Response due and Response status in Exceptions. A Finding or
progress update submitted after the request shall be detectable. Accept a
response reminder only after authorised review of the current recipients and
eligible overdue Alerts. Prevent duplicate same-day reminders for the same request.

The implemented pilot interval is configurable from one to 30 weekdays and
defaults to three weekdays from the request date in Europe/Zurich. The
[alert-based feedback target and calendar](../architecture/EMVO-Alert-Handling-Alignment.md#timing-and-monitoring)
remain open for process acceptance.

## FRS-EXC-008

The local synthetic test workspace shall exercise End User, MAH and NMVO views
and support a reset of its fixture store, including synthetic Pack Audit
Trails. Verify separation from operational data, delivery and production access.

## FRS-EXC-009

For the planned AMS Hub integration, match inbound records by unique Alert ID.
Show Hub Alert status, attributed Findings and closure information when
supplied. Provide a compact source summary in context/RCA and a dedicated
AMS Hub record tab with a readable, newest-first history, full source messages,
UTC timestamps and actor attribution. Preserve list scope across record tabs;
short event histories do not require configurable table controls. An Administrator shall be able to enable or disable automatic local
closure through a persisted setting. Audit the configuration change with its
actor, time and before/after values. When enabled, reconcile confirmed `Closed`
into local Case closure only when all linked Alerts are confirmed closed.
Record the origin, affected Alert IDs, applied configuration and source
observation in the audit trail and make repeated synchronisation safe.
Handling a later Hub reopening remains to be specified.

## FRS-EXC-010

The future background synchronisation shall consume paginated Hub investigation
changes by action time and match exact Alert IDs. Persist progress only after
the corresponding updates have been stored successfully. Use overlap and
duplicate detection to recover from retry or restart. Include changes for
locally closed Cases so that a later Hub reopening is detectable. Display
the last successful check and any failure or incomplete coverage.

Verify the API's time-window, archive and pagination limits and exercise
backlog recovery with 1,000 Exceptions. Confirm polling interval, initial
loading, cache freshness and reopening behaviour before implementation.

## FRS-EXC-011

Verified participants shall be able to retain optional plain-text comments for
all supported findings within the 1,000-character bound and retain private named
comment templates. Template ownership shall derive from current verified contact,
role and CRM organisation membership; reads/writes shall recheck current access.
Templates shall persist across authorised sessions, support versioned create,
edit, rename and soft deletion, enforce name/length/quota constraints, and retain
mutation/insertion events transactionally. Failed audit persistence shall not
leave a partial template mutation. Published comments shall be independent snapshots.

The investigation shall offer a compact Templates picker. Insertion shall preserve
the existing draft text and not submit a finding. Configuration shall be on a
separate My templates page with an internally constructed return to the exact
case or list context. Explicit same-tab navigation shall preserve the unsent draft
for up to 30 minutes in verified session/case scope. Restore supported answers only
when the case revision matches; otherwise restore only the comment with a review
message. Never restore authority-bearing publication/basis/submission values from
browser storage. If storing the draft fails, prevent silent draft-loss navigation.
Clear obsolete snapshots after submission and cached-page restoration.

This specifies the local verified-participant implementation under CHG-020;
NMVO closing-note templates and legacy case-only access are outside this increment.

## FRS-EXC-012

For the planned hosted TEST pilot, use a distinct store containing synthetic data,
explicit feature enablement, authenticated staff access and isolated service/source
credentials. Non-development execution shall not require disabling production
authentication or setting the environment to development. All invitation/update/
reminder links shall use the validated TEST participant origin. Validate gateway
Host/Origin, HTTPS cookies and narrowly trusted proxy peers; when crossing nodes,
verify private TLS and authenticate the private API. Public participant routes
shall not expose Operations administration, database access or fixture reset tools.

Keep capturing mail initially and enforce an approved-recipient boundary before
activating external test delivery. Record installed commit/manifest, schema,
configuration, retained fixture identity, supervised services, backup and rollback.
Verify the selected VPN/public mode from an external client. Existing production
Operations/Connect shall remain unchanged.

CHG-021 implementation: TEST runtime `42f85d6`, dedicated provider HTTPS
participant hostname, same-node loopback API and explicit TEST enablement.
Gateway/capture process configuration excludes database/source keys; fixed-origin
links, HTTPS cookies, Host/Origin/peer checks, TEST banner and aggregate command
ceiling are implemented. Staff remain on a private authenticated SSH tunnel;
VPN HTTPS staff access is not yet installed. Capturing mail has no external
delivery path. [Target evidence](../deployment/ALERT-DESK-TEST-2026-11-26.md)
records actual checks. Cross-node private TLS is not exercised by this same-node
deployment. Approved external mail, full restore/availability/timing and formal
protocol acceptance remain open; do not imply qualification of these controls.


## FRS-EXC-013

URS-124 / CHG-023: Eligible End User A24 cases shall provide a state-discrepancy
investigation with progress, own-side process/technical/other or not-my-side
findings; CAPA is required exactly for own-side findings. Support bounded optional
comments, private templates and amendment using the existing attributed/versioned
findings interface. Refuse identifier/upload fields, pack-on-hold and batch
commands for A24. Retain submitted text and event history; no pack transaction or
automatic local/Hub closure is triggered. Access is still rechecked by requesting
Location under FRS-EXC-003. MAH A24 entry remains outside this increment. Provide
matching NMVO participant preview and explicit pack-state guidance; missing batch
reference shall not be presented as the A24 investigation rationale.


## FRS-EXC-014

URS-125 / CHG-025: Use one active SendGrid dynamic template for invitations, codes,
case updates, findings requests and reminders. Permit SendGrid only in enabled TEST
with complete private configuration and an exact recipient allowlist. Use one
recipient, fixed HTTPS endpoint and disabled click/open tracking. Commit a delivery
attempt before network I/O, then persist accepted/failed/uncertain outcome and safe
provider reference. Never store bodies, codes, capabilities or API keys in receipts;
use a keyed fingerprint. Refuse automatic retries of unconfirmed outcomes. Expose
receipt history only to TEST staff with no-store/no-referrer; capture inbox contains
captures only. Keep key out of participant gateway. Require fresh invitations after
contact-version changes. Retain existing evidence through configuration rollback.


## FRS-EXC-015

URS-126 / CHG-028: Show A24 MAH information and a no-request explanation by default.
Use an existing persisted AlertDeskResponseRequest matching case ID, role=mah,
CRM organisation and current source hash to enable findings; a request for another
MAH or source revision shall not enable entry. Alternatively an explicitly submitted
own_cause declaration permits investigation and is retained in the attributed
findings event. Use the current-source/current-MAH latest event to continue that
workflow after reload. Recheck verified access, source basis and closed-case status
on submission; require CAPA exactly for own-side findings. Reject own_cause for
other roles/codes, pack-hold/batch/upload/comparison commands for A24. Enabling
MAH request routing must not itself send a message or create a deadline.


## FRS-EXC-016

URS-127 / CHG-029: Implement permanent email-first entry, neutral rate-limited
mailbox-link request and explicit single-use confirmation; keep raw capability
fragments out of logs/database. Use the existing template ID and dynamic CTA.
Bind short-lived WebAuthn challenges to the initiating browser, origin/RP ID, UV,
entered email and current invited grant. Record public keys/counters, authenticate
signed responses, and deny stale/revoked/wrong-scope credentials. Fresh proof
within ten minutes is required to enrol/revoke passkeys; revocation invalidates
that scope's sessions. Retain hashed eight-hour sessions independently per device,
legacy sessions until their existing expiry, and source/Location checks on reads
and writes. Snapshot current grants for magic links and explicitly select context
when multiple valid scopes remain. Schema 0057 is additive and evidence-protected.


## FRS-EXC-017

URS-128 / CHG-030: Centralise MAH visibility in the source-namespace and uniquely
product/GLN-matched access query. Admit A2/A3/A52; require an existing
AlertDeskResponseRequest matching case, role, CRM organisation and current payload
hash, or a same-source attributed MAH own-side finding, for A7/A24/A68. Fail
closed for unknown codes and unresolved product ownership. Apply identically to
all lists/searches, direct case/template endpoints, writes and bulk targets.
Staff may request a currently hidden conditional case after product/scope checks;
this does not itself send mail. Never let a forged submission self-authorise an
otherwise inaccessible case. Own-source evidence remains valid independently of
a later progress update; a new source version requires new matching evidence.

Render My account within participant navigation, with current read-only identity,
passkey status/list, Add passkey, secondary confirmed Revoke and separate Sign out.
Show the email alternative without treating it as self-registration. Sign-in
returns to cases, optional setup can be dismissed, and enrolment redirects with a
server-verified success notice. Check fresh proof server-side for key management;
show reauthentication only after a protected action needs it. Whitelist the
account return destination, retain HttpOnly/Secure cookies and existing origin,
membership, binding and expiry checks. No schema migration.


## FRS-EXC-018

URS-129 / CHG-031: MAH A2/A3 offers on_my_side, not_my_side and investigating
first, with no upload/comparison/error-category prerequisite. Require CAPA status
for own-side findings, including in_progress, retaining planned as a distinct
legacy value. Preserve optional comments, current-source/grant checks, replay-safe
amendments, audit and independent NMVO closure. Retain old other findings/answers
for compatibility, without making them mandatory for new submissions. End User
A2/A3 retains the batch/serial comparison and procedural/technical/other choices.

Implement additive schema 0058: original file bytes in MySQL MEDIUMBLOB, metadata,
source hash, submitting access/contact version and upload identity. Limit to five
files per alert source version/organisation/role and 5 MiB per file. Support PDF,
PNG, JPEG and UTF-8 TXT/LOG/CSV with extension/content checks. Use bounded JSON
commands at the exact-Origin gateway; never put credentials in that gateway.
Recheck session/current CRM/central case scope on every operation; reject stale
source and closed-case new uploads. Serialise quota checks with case locks; exact
retries reuse one attachment. Retain upload audit separately from findings.

Download as attachment/octet-stream with no-store/no-referrer/nosniff, validate
checksum and length, and do not render or execute files. Own-role/organisation
participants see current-source files; staff can retrieve all retained versions
from RCA with explicit earlier-version labels. No public links, deletion, automatic
batch copying or Hub write. Populated attachment downgrade must refuse evidence
loss. Existing passkeys/sessions/CRM/mail configuration remain preserved.


## FRS-EXC-019

CHG-040 supersedes the email-sign-in alternative in FRS-EXC-016. Email invitation
and mailbox code shall authorise setup only, with a 15-minute session restricted
to account display, passkey enrolment and logout. Registration shall require user
verification, rotate the session and only then permit normal participant access.
Returning sign-in shall require a passkey; old single-case email capabilities,
magic-link consumption, legacy sessions and context tokens shall not bypass it.
Retain enrolled keys when upgrading; invalidate pre-policy sessions/challenges.

Operations NMVO/admin staff shall be able to reissue setup without removing an
enrolled key, or explicitly reset access after recording the identity-check reason.
Reset shall revoke scoped sessions/keys and previous invitations, reject stale
forms, retain operator attribution and make unconfirmed mail delivery visible.
Recovery shall not grant a role or change CRM membership. Refuse last-key removal
until a replacement is enrolled. Use the existing flexible SendGrid template.

## FRS-EXC-020

CHG-041: VerifyIt history shall navigate by exact Alert ID to the correct environment.
No person is authenticated and no permission granted by this URL. The browser shall
require independent Alert Desk sign-in and enforce current End User requesting-
location and source-namespace scope. Unknown, ambiguous, unavailable and delayed
cases shall share a neutral retry response. Preserve only a bounded internal return
route through sign-in/setup; exclude patient data and device/NMVS credentials.
This requirement does not implement VerifyIt-based authentication or a third-party API.

## FRS-EXC-021

CHG-042 implements the closure portion of FRS-EXC-009/CHG-002. Provide persisted,
audited administrator opt-in and bounded background polling, with network work
outside business transactions. Match each local exception's exact source Alert ID;
only a confirmed overall Hub Closed state may close it. Do not infer closure from
party findings/status, a missing alert or an error. Do not close similar/batch peers,
write to Hub/NMVS or release packs. Reject stale source/review/policy decisions.

Retain source/environment/time and available external attribution/reason/history,
link the local action to its observation, and make closure idempotent. Monitor
locally auto-closed cases: a confirmed later non-Closed status shall create a local
To do review task with prior closure retained in history. Missing status shall not
reopen. Full change-feed synchronisation remains outside this requirement.
