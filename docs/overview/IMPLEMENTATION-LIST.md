# SMVS Operations implementation list

This list tracks product work. The Exceptions To-do list tracks individual
alerts that require follow-up.

The 2026-11-16 checkpoint below tracks the remaining work for the current local
release. Dated sections further down preserve earlier decisions and milestones.

## Next

- [ ] **CHG-029 — Accept returning participant sign-in on TEST.** Email-first
  passkey/Magic Link flow with existing SendGrid template, fresh-proof key
  management, scoped eight-hour sessions and migration 0057. Execute real-device/
  inbox/recovery checks in the [guide](../deployment/ALERT-DESK-PARTICIPANT-LOGIN.md).

- [ ] **CHG-028 — Accept conditional MAH A24 on TEST.** Information/no-request
  state, matching NMVO request or explicit own declaration, attributed progress/
  findings/comments/CAPA; no automatic mail or pack transaction. Technical checks
  passed; owner acceptance remains open.

- [ ] **Alert Desk email languages (deferred by owner).** Add preferred language
  to the CRM contact and allow the participant to change it in Alert Desk. Define
  supported languages, fallback and template selection before implementation.

- [ ] **CHG-025 — Activate and validate TEST email.** Controlled SendGrid transport,
  shared template and private receipts are implemented; configure the private
  Mail Send key and active template ID, then verify approved participant delivery.
  TEST runtime `c20f2f1`, schema 0056 and both real contact addresses are installed.
  SendGrid is active; owner confirmed invitation/code access. Replace the invalid
  email CTA in the active SendGrid template using the corrected HTML/text assets;
  verify the corrected link and independent End User access.
  Fresh invitations are required after contact-version changes.
  [Setup](../deployment/ALERT-DESK-SENDGRID-TEST.md).

- [ ] **CHG-024 — Combined Exception audit/history.** Current Audit trail shows
  only NMVO/local review events. Include retained End User/MAH submitted findings,
  CAPA/comments and amendments with source attribution. Design retained Hub event
  observations before adding them to durable history; no silent remote lookup on
  opening the audit view. Keep Pack Audit Trail and private template drafts separate.
  [Recorded scope](../validation/CHANGE-REGISTER.md#chg-024--combined-exception-investigation-history-recorded-not-implemented).

- [x] **CHG-021 — Install Alert Desk on shared synthetic TEST.** Runtime `42f85d6`,
  schema 0055, dedicated public participant HTTPS, private staff tunnel and captured
  mail. VerifyIt data/configuration and PROD unchanged.
  [Installed evidence](../deployment/ALERT-DESK-TEST-2026-11-26.md).
- [ ] **CHG-021 — TEST acceptance.** Execute the
  [20-case validation guide](../validation/ALERT-DESK-TEST-VALIDATION.md) with
  named review, timing-policy decision, controlled test recipients and recovery
  evidence. Technical smoke checks are not formal acceptance. Address the four
  hosted SQLite downgrade test limitations without changing VerifyIt. Enable and
  verify approved external test email before independent participant testing.

- [x] **Alert Desk — personal comment templates (CHG-020 / URS-122), local participants.** Named,
  private templates with Insert / Save as template / Manage; durable verified-owner
  scope across sessions/devices, editable draft insertion and unchanged published
  comments. Review making comments available beyond Finding = Other issue.
  General comments for all findings are implemented locally (increment A).
  No automatic sending, finding selection or Case closure. Define participant
  ownership using existing verified CRM contact/access scope and audit mutations.

- [ ] **Local CRM relation/integrity trial (CHG-011).** Review MAH → Self-declarations
  lookups (structured AND/OR conditions, Unique match/Min/Max and configured outputs), private views, export/filter/sort and the
  new Data integrity page. Requirements: URS-111–114, URS-001 draft v0.14.
- [ ] **After trial feedback: update the FRS, RA and RTM** for URS-111–113,
  discriminator behaviour, applicability scope, uniqueness enforcement and
  integrity findings. No FRS approval or formal validation is implied by the trial.
- [ ] Review the existing duplicate MAH/year declarations and ambiguous or
  missing assignments explicitly; do not merge/delete source evidence automatically.
- [ ] After reviewed duplicate cleanup, add a database-level unique MAH/year
  constraint and verify concurrent creation/assignment paths. The trial import
  service rejects duplicate assigned pairs under MAH locks; existing historical
  duplicates are retained for review.
- [ ] Confirm the annual expected-declaration population and dates. The trial
  missing-declaration check uses current signed-agreement/invoice eligibility
  as a review scope, not a historical or overdue determination.

- [ ] **Top priority — system validation.** Use [VP-001](../VP-001%20Validation%20Plan.md)
  to baseline the existing release, confirm intended use and applicable
  requirements, reconcile URS/FRS with the implemented workflows, and prepare
  risk-based tests, traceability and a validation report for release review.
  Draft [requirements traceability](../validation/RTM-001.md) and
  [risk assessment](../validation/RA-001.md) are available. Confirm the release
  scope and roles before preparing the formal acceptance cases.
- [ ] [CHG-003](../validation/CHANGE-REGISTER.md#chg-003--transaction-audit-and-protected-retention).
  Verify audit coverage for every user and system transaction and specify the
  protected audit archive, retention and backup/restore controls.
- [ ] Complete Alert Desk pilot acceptance for response deadlines, overdue views
  and reminders. The owner reports the rest of the pilot tested. Review the
  implemented three-weekday request interval against the documented
  two-working-day alert-based feedback target before fixing acceptance criteria.
- [ ] Complete business acceptance of [CHG-001](../validation/CHANGE-REGISTER.md#chg-001--ams-hub-in-exceptions)
  for the current pre-release. The local Exception detail and RCA show AMS Hub
  status, attributed Findings and history on request. An inbound OBP Finding in
  UAT remains to be verified.

## After the validation priority

- [ ] Implement the [automatic local Case closure rule](../validation/CHANGE-REGISTER.md#chg-002--automatic-local-closure)
  with an audited enable/disable setting once the incoming Hub status has
  been verified. Discuss [background change synchronisation](../validation/CHANGE-REGISTER.md#chg-004--hub-synchronisation-proposal)
  and the local response to a later Hub reopening. Check whether A71 can
  identify failed distribution to the relevant market.
- [ ] Link the standalone synthetic test workspace from the development menu.
- [ ] Add live packshot intake and display submitted images in RCA details.
  Add report coverage and upload evidence to A2 groups and retain pack-level
  investigation for A3.

## Planned

- [ ] Centralise portal colours in shared CSS variables for backgrounds, text,
  borders, controls, status messages and charts. Preserve the current light
  palette and verify contrast. The dark theme remains deferred.
- [ ] Add a central task overview for CRM Notes with record links and filters
  for area, open/completed status and flag (Important, Review later or no flag).
- [ ] Evaluate the Delta Snapshot report for product, batch and pack history.
  Confirm which historical periods and data changes can be reconstructed.
- [ ] Review parent company links for invoice routing.
- [ ] Design on-demand company summary drafts and review a separate company news
  view for events such as announced acquisitions. Retain imported company size for reference.
- [x] Import historical self-declarations with RX sales groups and packs sold,
  link agreements and contract documents to MAHs, and show a fee preview.
- [ ] Implement [self-declaration invitations, Tally intake and delivery](../integration/self-declaration-workflow.md).
- [ ] Prepare Bexio as the invoicing system from 2027-01-01.

- [ ] Review the staged Airtable MAH and Contacts columns. Map agreed CRM
  fields, contract status and verified Alert SPOC assignments.
- [ ] Agree report delivery rules by contract status and implement reviewed
  SendGrid delivery with recipient and outcome history.
- [ ] Produce End-user monthly reports with prevention tasks and reviewed
  workflow context. Carry confirmed recurring process issues into CAPA follow-up.
- [ ] Extend A7 rule coverage after reviewing labelled examples, including
  same-location decommissioning, delegated operations and robot retry patterns.
- [ ] Validate event coverage for geographic pattern analysis and document
  exceptions for known workflows.
- [ ] Configure and validate the OpenAI search prototype with general queries.
- [ ] Extend the audit trail for registrations and permissions and complete
  participant-access checks before broader rollout.
- [ ] Prepare Incident Report text for CANEA once the required template is available.

## Available

- [x] Local Alert Desk pilot with participant invitations, findings and batch
  updates. Operations RCA summarises participant findings and supports single and
  batch decisions with an audit trail.
- [x] Exceptions Case status, Waiting for, Response due and Response status.
  Admin settings control the response interval. Staff can review overdue
  reminder recipients before sending.
- [x] Standalone local Alert Desk test workspace with resettable synthetic cases
  and Pack Audit Trails.
- [x] Shared CRM Actions with dated, checkable Notes and Important / Review later
  flags for MAHs, Agreements, Self-Declarations, Contacts, End Users and IT Suppliers.
- [x] Catalogue Overview with current counts and Swiss MAH breakdown. Exceptions
  Alert Trends with monthly counts and drill-downs to the matching alerts.
- [x] Direct UAT API checks verified Alert and history retrieval and an End-user
  investigation status update. NMVS Alerts displayed the updated history.
- [x] Operational imports and scheduler controls.
- [x] Exceptions, Pack Audit Trail and upload evidence.
- [x] Local RCA, Resolve and Reopen, including selected batch actions and an
  audit trail.
- [x] A7 Export and Destroy analysis, versioned rule scope and preview with
  confirmed application to selected cases.
- [x] Configurable text size and an Actions area above the Exceptions list.
- [x] Initial internal A2/A3 monthly drafts grouped by provisional SAI holder,
  product and batch, with a separate review of unresolved assignments.
- [x] Stage Airtable MAH and Contacts CSV exports for column and relationship
  review under CRM.
- [x] Import the Contacts directory and support reviewed SPOC and Alert contact
  assignments from the MAH profile.
- [x] Maintain MAH master records with create, edit, archive and restore. Seed
  the agreed identity fields from staged MAH data and retain source provenance.

Related references: [Implementation status](IMPLEMENTATION-STATUS.md),
[evidence-guided investigation](../architecture/Evidence-Guided-Alert-Investigation.md)
and [CRM proposal](../architecture/Shared-Investigation-and-CRM-Proposal.md).

## CRM End Users

- [x] Stage the End Users export and review exact matches to the current NMVS
  organisation snapshot. Flag duplicate or differing source labels.
- [x] Add the CRM End User profile with exact-match and manual links by stable
  NMVS organisation identity. Show imported CRM information separately.
- [x] Create, edit, archive and restore End Users and assign existing CRM contacts.
- [ ] Confirm how to reconcile later exports without a stable Airtable record ID.
- [ ] Add an optional single Software Product selection per End User. Use a shared
  catalogue of software used to connect to NMVS and maintain IT Supplier separately.

## CRM IT Suppliers

- [x] Stage the Airtable export and show suppliers in a searchable CRM directory.
  Review candidate links to Contacts and End Users.
- [ ] Confirm supplier identity and editable fields before creating maintained
  supplier records and linking suppliers to the Software Product catalogue.

## Portal identity and access

- [x] Add the opt-in internal passkey pilot with invitations, user lifecycle,
  Administrator and NMVO roles, and server-side access checks.
- [ ] Add recovery codes, supervised recovery and authentication audit events.
- [x] Store CRM column preferences per authenticated user and directory.
- [ ] Release MAH reports to explicitly assigned SAI holders after review.

- [x] Unify CRM directory filter controls and store visible filters and default values per signed-in user, with reset and explicit-link precedence.

- [x] Personal CRM column selection per account and directory, with immediate preview and independent reset.

- [x] Persist CRM column order, with accessible up/down controls and reset.
- [x] Define a shared typed CRM business-field catalogue for list columns and future view conditions, with current-value precedence and labelled source-only values.
- [x] Apply the shared data-first hierarchy, consistent buttons and tabs-before-title layout across operational and reference portal pages.
- [x] Add manual contact creation and data-first CRM typography, with module tabs first and consistent creation buttons beside titles.
- [x] Keep CRM record navigation visible during section editing and provide guarded keyboard shortcuts for record, tab and list review navigation.
- [x] Move existing MAH, Contact and End User record actions to a right-hand toolbox opened from the record navigation.
- [x] Provide a compact CRM toolbar and responsive right-hand View toolbox (Conditions, Columns, Save view), with Apply preview and keyboard support.
- [x] Replace filter visibility configuration with named CRM views combining conditions, columns, order and a personal default. See `docs/technical/CRM-LIST-VIEWS.md`.

- [ ] Connect live self-declaration lifecycle states to outstanding-response views.
- [ ] Consider shared CRM views and OR condition groups after the personal-view workflow is accepted.


### 2026-11-08 — Shared table views

- [x] Extend personal views, column selection/order and right-hand toolboxes to non-CRM record/report tables.
- [x] Apply core directory and related-list conditions before pagination; retain view context in record navigation.
- [x] Move existing table actions into the shared Actions toolbox without changing their operation scope.
- [x] Document retrieved report-scope limits and personal defaults in the User Guide and UI guidelines.

### 2026-11-09 — Public deployment security and Tally registration

Target: Infomaniak Jelastic; DNS Cyon; `https://operations.smvs-gmbh.ch`.
The portal is intended to be public with passkey access. Only nginx should have
public ingress; application/DB access remains private.

- [x] Review the current application, local DB connection and installed dependencies; record scope, positive controls, findings and acceptance criteria in [Security Review 2026-11-09](../technical/SECURITY-REVIEW-2026-11-09.md).
- [ ] Package A: update affected certifi, lock dependencies; enforce production settings; verify DB TLS/hostname; separate minimal runtime/migration/worker privileges; establish supervised ASGI deployment.
- [ ] Package B: shared login/resource limits, server-side idle expiry, recent passkey verification for critical account operations and consistent security headers.
- [ ] Package C: authenticated actor for Resolve/Reopen; security events for account changes/downloads; remove sensitive query/body logging; restrict external AI inputs.
- [ ] Package D: implement/approve protection against SQL-dump exposure across serial fields, raw evidence, artifacts and saved searches; separate encryption keys; encrypted backups and restore tests; retention/erasure process.
- [ ] Recheck actual nginx → Apache (if retained) → Uvicorn deployment, certificate/Origin forwarding, private DB firewall, alternate hostnames and IPv6; independent security test before public real-data release.
- [x] Package E local implementation: End-User registration via Tally (public activation remains pending): signed bounded webhook, submission idempotency, pending CRM review, subsequent NMVS linking, encrypted temporary security question/answer with explicit deletion lifecycle. No automatic internal portal role assignment.

The review itself does not remediate these findings or approve deployment.

### 2026-11-09 — Proposed VPN core / public collaboration separation

- [x] Document the recommended [private core / public collaboration architecture](../architecture/Operations-Core-and-Collaboration-Portal.md), retaining all security-review measures.
- [ ] Confirm and enforce VPN-only Operations access with passkeys and private DB, including provider hostnames and IPv6.
- [ ] Define a minimal investigation publication/contribution contract, separate public deployment/store, participant access and internal pull/outbox exchange.
- [ ] Keep the public Tally registration intake separate from the RCA-only communication scope; retrieve pending registrations internally without exposing CRM routes.

The earlier public-core target remains historical context; this is the proposed
replacement topology and has not been deployed.

### 2026-11-09 — End-user registration workflow

Historical buffered implementation below; deployment was superseded by the
stateless Connect architecture in the following section. No public database is
required for the selected architecture.

- [x] Separate public Tally intake/confirmation ASGI app with its own metadata/store; no Operations routes or NMVS credentials.
- [x] Stable w7AWGA field mapping, HMAC webhook validation, bounded payloads and submission-level idempotency.
- [x] Encrypted temporary intake/security data; expiring single-use confirmation link; GET does not confirm.
- [x] Durable SendGrid mail queue with supplied template ID; explicit sender/link-placeholder configuration, no implicit retries of uncertain deliveries and controlled resend.
- [x] Internal pull/acknowledgement after CRM commit; provisional CRM End User/contact, review dashboard and attributed workflow actions.
- [x] Email confirmation/review/manual NMVS stages; duplicate checks, stale-form rejection, reviewed-data change detection, security-data access and erasure.
- [x] Personal list views and Actions toolbox; portal User Guide, integration/cutover instructions and a repeatable isolated test workspace.
- [ ] Supply/verify the SendGrid sender and existing template's confirmation-link placeholder; set the API key locally.
- [ ] Deploy/harden the isolated public intake, choose its hostname, provision separate DB/secrets, configure the signed Tally webhook and supervised mail/pull/purge processes.
- [ ] Run a controlled real end-to-end test and reconcile pending legacy PHP/Airtable confirmations before switching senders. Current public workflow has not been changed.

### 2026-11-09 — SMVS Connect direct registration boundary

- [x] Replace the selected public-buffer design with a stateless Connect gateway; the old intake is retained only for local compatibility.
- [x] Fixed authenticated private commands for signed submissions and one-time email confirmation; no public CRUD/list/resend/approval endpoints.
- [x] Internal atomic receipt/outbox plus CRM registration transaction, with replay-safe commits and no acknowledgement on uncertain persistence.
- [x] Internal SendGrid/cleanup worker, direct status updates, local resend and seven-day encrypted security-data lifecycle.
- [x] Public deployment allowlist excludes database drivers, core models, encryption/mail keys; add migration 0041 locally. Full suite: 448 tests passed.
- [x] Verify Connect DNS, matching Let's Encrypt certificate and HTTP 308 redirect; reach internal node 207849 at 10.100.32.195 from Connect.
- [x] Configure primary MySQL 10.100.36.111: restricted TLS-only runtime user for 10.100.32.195; migrate and verify all 58 local tables into the previously empty smvs_operations schema. Preserve other schemas and local source.
- [x] Stage current private runtime separately and verify CA + pinned-certificate TLS and plaintext rejection. Full suite: 454 tests passed.
- [x] Stage and smoke-test the stateless Connect source on public Apache node 221302 without activating it or transferring core credentials.
- [x] Deploy current internal code, CA-verified private TLS and source-IP restrictions; supervise private API/mail/cleanup and public ASGI processes.
- [x] Public synthetic and actual-form end-to-end acceptance; user disabled Airtable producer, automatic Operations mail enabled. Preserve outstanding old PHP confirmation links.

### 2026-11-10 — Connect activation and controlled acceptance

- [x] Main portal private HTTPS and production-hostname administrator passkey enrolment (user confirmed success).
- [x] Activate stateless Connect on public Apache node 221302 under Supervisor and a cron startup watchdog; no public database or mail worker.
- [x] Fixed NGINX upstream, exact route allow-list, body/time/rate limits, HTTP redirect, and disabled HTTP/HTTPS access logging. Preserve ACME challenge path.
- [x] Verify public pages/assets, private route rejection, unsigned webhook rejection and cross-origin confirmation rejection.
- [x] Add a one-receipt-only internal mail command with a two-registration isolation regression test. Full suite: 456 tests passed.
- [x] User added TCP 8443 from Connect node 10.100.37.97/32 in internal environment firewall. Verified CA TLS, permitted source, authenticated invalid-token 400 and missing-bearer 401.
- [x] Public synthetic registration and identical replay both accepted with one receipt/CRM workflow record; exactly one confirmation mail accepted by SendGrid for reinhold.sojer@smvo.ch.
- [x] User confirmed the cloud test email; verified Needs review, email_confirmed audit event, linked CRM records and erasure of receipt payload / one-time token.
- [x] Actual-form Tally smoke test passed: receipt/workflow ID 2, linked CRM records, exactly one automatic mail, explicit confirmation, Needs review, audit event and receipt/token erasure.
- [x] User confirmed direct Tally/Airtable integration disabled and Connect webhook active. Empty mail queue at cutover; registration-mail RUNNING/autostart true, separate purge-only worker stopped/autostart false. Preserve old PHP endpoint/token store for outstanding links.
- [ ] Configure automatic DNS-01 certificate renewal for operations.smvs-gmbh.ch (current certificate expires 2027-02-07).
- [ ] Remove the temporary Mac hosts entry with administrator privileges after DNS/browser verification; authoritative DNS now returns 10.100.32.195.

### 2026-11-10 — Real Tally field compatibility

- [x] Diagnose actual 422: layout UUIDs differed from webhook question IDs. Correct all 20 field IDs in Connect and private API.
- [x] Add independent synthetic fixture with real observed field-key/option structure and safe diagnostic logging tests. Full suite: 458 passed.
- [x] New actual-form test with a 13-digit synthetic GLN completed and confirmed; old ten-digit test remains rejected without creating CRM records.
- [ ] Add matching 13-digit GLN validation in Tally to avoid post-submission format errors.

- [x] Administrator-only deletion of direct registration workflows, with optional
  atomic deletion of linked unshared CRM End User/contact; explicit confirmation,
  stale-form protection, minimal deletion audit and tombstones preventing replay.
- [x] Guarded permanent deletion in CRM Actions for End Users, contacts and MAHs;
  archive remains available for reversible removal.

- [x] Persist imported MAH SPOCs and Alert contact groups using unambiguous existing
  CRM contacts; repeatable backfill and import-order-independent seeding, preserving
  manual selections. Surface unresolved references on the MAH Contacts card.

### 2026-11-10 checkpoint and next deployment

- [x] Record the private/public Jelastic topology, deployed feature baseline and
  local-only changes in [deployment status](../deployment/STATUS-2026-11-10.md).
- [x] Develop and test imported-contact deletion locally: retain MAHs/End Users,
  detach only contact assignments and prevent recreation by Airtable reimport.
- [x] Upgrade local MySQL to 0043; Jelastic remains on 0042.
- [ ] Locally accept the imported-contact deletion UI, then push the reviewed
  commit and explicitly deploy it with migration 0043 and a production smoke test.
- [x] Adopt local development → tests → commit → Git push → identified deployment;
  use the server for bounded external integration smoke tests, not primary development.

### Shared Alerts Management concept — 2026-11-10

- [x] Review supplied End-user/NMVO manuals and document an evidence-guided End-user
  pilot, pharmacy/wholesaler checks, shared case model and MAH extension in the
  [Shared Alerts Management concept](../architecture/Shared-Alerts-Management-End-User-Pilot.md).
- [ ] Agree Collaboration boundary (stateless dedicated API vs outbound projection),
  participant attribution, access expiry and initial attachment policy.
- [ ] Build local case/participant/publication model and participant-view preview.
- [ ] Add scoped invitation/session protocol, guided contributions, proposal
  responses and NMVO-only local resolution/reopening with auditable bulk scope.
- [ ] Integrate CRM affiliation change/archive/deletion with grant revocation before
  external access goes live; preserve internal/external message audiences.
- [ ] Run synthetic local/adversarial tests and controlled pharmacy/wholesaler
  release acceptance; gate photos on inspection/storage controls.
- [ ] Review the actual AMS Hub contract and add MAH participation in phase 2.

### EMVO gold standard and NMVO closure — 2026-11-10

- [x] Directly review the supplied EMVO-00306 copy and record source fingerprint,
  section/step mapping and owner-confirmed precedence over product manuals in the
  [EMVO alignment](../architecture/EMVO-Alert-Handling-Alignment.md).
- [x] Record the SMVS closure policy: the responsible NMVO controls investigation
  and closure; do not enable the source's optional MAH/End-user closure permissions.
- [ ] Derive a versioned guidance catalogue from End-User-01/02/03 and wholesaler
  variations, with source-step references and reuse of existing evidence.
- [ ] Add two-working-day feedback/progress monitoring with an approved business
  calendar, urgent-case handling and bounded reminders; monthly reports supplement it.
- [ ] Separate local work completion, the reasoned NMVO investigation outcome and
  external acknowledgement. No automatic benign closure on silence or unknown cause.
- [ ] Define any further Swiss A2/voluntary-serialisation deviation explicitly;
  never silently substitute monthly-only handling for the designated baseline.

### Shared investigation participant preview — first local increment

- [x] NMVO-only read-only preview from RCA, with explicit limited projection, SAI
  context, case-specific full transmitted serials and no automatic publication of raw messages or RCA notes.
- [x] Versioned pharmacy/wholesaler guidance for A2/A3/A7/A24/A52/A68 with source-step
  references, progress feedback and NMVO closure ownership.
- [x] Reuse an existing accepted same-location A7 sequence as a limited chronology;
  opening a preview never acquires a report or writes a review.
- [x] Local wide/mobile visual review and access/privacy/read-only tests; full suite
  477 passed. Local portal running at localhost:8012 for user review.
- [ ] Review the participant projection, then add persistent case/participant/
  publication records, the approved working-day calendar and scoped access protocol.

### Shared investigation clarification — 2026-11-10

- [x] Analyse Austrian AMVO-005-2.0 with glossary, plus official Irish/German
  guidance; record national differences in [NMVO guidance comparison](../architecture/NMVO-Guidance-Comparison.md).
- [x] Adapt local preview for exact serial comparison and bounded Snapshot batch
  constraints; distinguish A7 participant confirmation from known-issue status.
- [ ] Add typed source-traceable batch constraints and approved format-code mapping.
- [ ] Persist participant assessment, known-issue/CAPA references and NMVO decision
  audit after scoped case/access model.
- [ ] Deferred: successful-Verify volume/diversity analysis; first establish data
  coverage, legitimate-process baselines and reviewed exception handling.

### ADAM End-user guide review — 2026-11-10

- [x] Review AMVS-UG-1015 v2.0, including pack-data/step screenshots; document
  source-backed workflow, audience, notification and delegation behaviour in the
  [NMVO comparison](../architecture/NMVO-Guidance-Comparison.md).
- [x] Distinguish reported Austrian L5 error rates from unproven ADAM-only or
  Europe-wide impact; define candidate evaluation metrics for SMVS.
- [ ] Include resume, draft and attributed amendments in guided contributions;
  preserve potential cause separately from confirmed findings and invalidate
  dependent checks after material evidence changes.
- [ ] Before MAH participation, enforce explicit audience publication across
  comments, summaries, attachments and notifications.
- [ ] Later: scoped upload-only mobile QR and reviewed, revocable location
  delegation. Obtain remaining workflow/operational appendices if needed.

### Effective, efficient RCA and CAPA — owner decision 2026-11-10

- [x] Document the minimal-input principle and organisational improvement goal in
  the [Shared Alerts Management concept](../architecture/Shared-Alerts-Management-End-User-Pilot.md#design-principle-effective-efficient-rca-and-organisational-learning).
- [ ] Implement conditional questions, evidence reuse and concise confirmation;
  test the routine path with a few meaningful clicks, without mandatory duplicate
  narratives, unsupported cause confirmation or unnecessary attachments.
- [ ] Add proportionate corrective/preventive actions, reuse of known issues and
  external CAPA references; owner/date/effectiveness review for relevant issues.
- [ ] Keep NMVO case decisions and improvement-action status separate, with
  attributed amendments and recurrence/effectiveness follow-up.
- [ ] Evaluate participant effort, clarification/abandonment, decision quality and
  recurrence; use monthly End-user reports for concrete prevention guidance.

### RCA preparation before participant questions — 2026-11-10

- [x] Add shared read-only automatic pre-checks to RCA and staff preview: exact
  batch comparison, current Snapshot identity, serial/batch lengths, explicit
  unknown results and retained same-location repeated-operation evidence.
- [x] Add explicit, role/origin/source-version guarded **Prepare pack evidence**;
  reuse the existing exact-pack background queue without duplicate requests.
- [x] Route A2 to upload history, serial length discrepancies to pack comparison,
  and IMT/unknown responsibility to NMVO review instead of automatic retrieval.
- [x] Ask for the reason for an already documented repeat instead of requesting
  the same sequence again. Keep local work status and source values unchanged.
- [ ] Replace remaining detailed participant questions with the scoped, persistent
  short confirmation/action flow after the case/access model is implemented.

Validation for the pre-check increment: 484 tests passed; wide/mobile rendering
checked without horizontal overflow. Local portal and pack-report-only worker
started for review; no queued local pack requests existed at worker startup.
No Jelastic deployment or production source request was performed.

### Local Snapshot refresh and Run now — 2026-11-10

- [x] Process the previously queued local Snapshot request and publish the
  2026-11-10 Snapshot: 5,737 observed products and 50,584 observed batches;
  participant Snapshot also advanced to 2026-11-10. Selected SAI remains unchanged.
- [x] Verify A7 exception 2551: both batch roles found; serial and batch lengths
  consistent with the retained exact-batch reference.
- [x] Make normal Snapshot import handlers publish the working catalogue and
  participants after staging, with retained safe publication-failure diagnostics.
  Historical backfill remains staging-only; rollback/correction guards remain.
- [x] Add `--serve-manual`, a distinguishable manual-worker heartbeat and clear
  UI text: Run now queues work and does not start a scheduler process.
- [x] Start the local manual-request worker without triggering overdue automatic
  imports. No Jelastic deployment or automatic cadence changes.

### Origin and predefined measures — 2026-11-10

- [x] Specify Origin separately from cause type, reporting actor, action owner and
  NMVO decision owner; keep it distinct from AMS Hub Reason and source market.
- [x] Define an initial SMVS action catalogue for short RCA/CAPA contributions,
  including existing-action reuse and investigation vs implemented-action states.
- [ ] Persist reviewed Origin and optional concrete party references with an
  explicit unknown/disputed state; never infer confirmed responsibility from code
  A2, a Technical label or transaction origin alone.
- [ ] Add short selectable measures with independent action status; require text
  only for relevant gaps/exceptions, and preserve codes/labels/catalogue versions.
- [ ] Later provide audited administrative catalogue maintenance and confirmed
  Origin/action/effectiveness reporting; verify any AMS Hub mapping separately.

- [x] Trace proposed measures to reviewed source steps and distinguish explicit
  corrections from SMVS preventive/CAPA extensions in the
  [measure provenance table](../architecture/NMVO-Guidance-Comparison.md#which-proposed-measures-are-actually-defined-by-the-reviewed-sources).
- [ ] Carry source/version/step and action kind (investigation, correction,
  prevention) in the future versioned action catalogue.

### Simplified participant action confirmation — superseding clarification

- [x] Standard End-user response requires at most the explicit optional commitment
  checkbox **Corrective measures will be taken**; no mandatory action catalogue,
  explanation, owner/date or effectiveness form for routine submission.
- [ ] Persist unchecked/checked confirmation with contribution provenance; never
  preselect it or interpret it as completed action, confirmed cause or closure.
- [ ] Keep action details optional and extended CAPA follow-up proportionate to
  recurrent/systemic or otherwise significant issues, coordinated by SMVS.

### Searchable NMVS organisation assignment — local UI fix

- [x] Add name/organisation-ID search, accent-insensitive matching, empty-result
  feedback and explicit Use selection / Save link separation; Cancel/Escape do
  not apply changes. Preserve a standard-select fallback without JavaScript.
- [x] Display the published participant Snapshot date and explain daily report
  generation. Browser checks cover search, cancellation and wide/mobile layout;
  11 CRM portal tests pass.
- [ ] PROD still requires deliberate deployment/publication review: read-only
  diagnostics found participant publication 2026-09-26 and newer staged Snapshot
  acquisitions. Dr. Gmeiner was absent from the inspected latest staged
  Organisations section; new registrations may await the next daily report.
  No production data or service changes were made for this investigation.

### Final participant-input clarification

- [x] Record that Shared Investigation is not an audit of the End-user organisation
  or its quality-management system; no routine CAPA proof or effectiveness audit.
- [ ] Add optional **Additional findings** and **Corrective measures / comments**
  fields to the future persisted short response, alongside the explicit commitment
  checkbox. Our own decision/contribution audit remains required.

### Connect shared-investigation design preview — 2026-11-10

- [x] Build a standalone localhost-only synthetic click-through at port 8013, with
  Investigation / Shared updates / Pack details and A7/A3 scenarios.
- [x] Demonstrate the minimal finding, proposed Origin, optional corrective-measures
  commitment and two optional free-text fields; append simulated updates while
  preserving NMVO decision ownership.
- [x] Verify responsive/keyboard interaction and the isolated asset-only app; no
  database, live source/API, registration relay or public gateway changes.
- [ ] Review the [Connect UI prototype](../technical/CONNECT-UI-PREVIEW.md) with the
  owner before implementing scoped durable case/publication/contribution access.

### Connect feedback: exception-first view

- [x] Specify a proposed compact explanation/evidence view that works without Pack
  History, using source-labelled Exception observations without inventing audit
  events or assuming all IMT data are unavailable.
- [ ] Review two-tab layout (Investigation / Shared updates), with expandable
  Alert details and one combined evidence card; remove redundant empty history
  and Next steps panels from the candidate participant layout.
- [ ] Add a fictional IMT/no-history scenario after layout agreement; map the
  English user explanation from verified code/operation/state combinations and
  retain original messages. Keep real submitted identifiers out of fixtures.


### Evidence-led triage and focused Shared Investigation

- [x] Record the owner decision: supported same-location A7 may be resolved locally
  by the NMVO without a mandatory participant questionnaire; prevention notification
  follows. Existing preview questions are not the default routine workflow.
- [ ] Simplify internal A7 evidence/decision presentation; retain source uncertainty,
  manual/automatic decision attribution, reversible resolution and notification status.
- [ ] Define and review explicit versioned conditions before enabling automatic local
  resolution; keep external closure separate and avoid silently expanding operations.
- [ ] Prioritise the A3 End-user path: reuse pre-checks, request a pack photograph
  through scoped secure upload, and ask focused technical-check questions.
- [ ] Reuse upload coverage and product/batch history for A2/A3 MAH questions; require
  serial-level evidence before claiming this pack was uploaded. MAH external access
  remains a later phase; support internal follow-up first.


### Revised Connect proposal for owner review

- [x] Build `/proposal` beside the initial preview: two tabs, compact pack identity,
  expandable evidence/details, source-labelled Intelligence and alert-type paths.
- [x] Demonstrate A3 with matching serial length but unconfirmed pack upload, A2 with
  explicit upload-search coverage, and an already locally resolved same-location A7.
- [x] Include short pack comparison/technical checks, filename-only packshot selection,
  optional comments/commitment and append-only simulated shared updates.
- [ ] Review the revised layout and per-type questions before implementing durable
  contributions, controlled photo uploads, coordination tasks or participant access.


- [x] Correct the Connect proposal: source-based operation-code explanation above
  Intelligence; remove the fictional “checking the upload” progress card.
- [ ] Refine the versioned investigation catalogue by operation code, API context,
  attempted operation and state/IMT facts, with reviewed variants and safe fallback.


- [x] Clarify the Connect prototype as End-user view; add a concise product → MAH →
  location → attempted operation → alert narrative and expandable fictional contacts.
- [ ] Add reviewed case-specific location/MAH contact projection (including explicit
  organisation fallback where no location contact exists); later tailor MAH questions
  and authority/Swissmedic escalation without inferring access from CRM relationships.


### A2/A3 specification review and investigation context

- [x] Analyse supplied Hub FRS, EMVS URS and NBS v16.2 for local validation, IMT
  routing, distribution-related A2, Pack Not Found wording and partial pack uploads.
  Record provenance and derived requirements in the A2/A3 architecture analysis.
- [ ] Verify current EMVS3134/REST/Exceptions mappings: missing-batch condition →
  final returned operation code versus alert type; resolve historical ambiguities.
- [ ] Refine Connect explanations by actual local/IMT/business-process context;
  remove generic assumptions of all-market searches or never-uploaded batches.
- [ ] Add source-backed rule/mapping acceptance cases from FR-INV-CTX-01–08 before
  enabling production explanations or any automatic decision for these branches.

### Shared case proposal based on a local exception

- [x] Inspect a local A3 read-only: bulk verification, no IMT, exact organisation/
  location association, SAI identity available, other product batches present but
  reported batch absent in the current Snapshot; no exact-batch serial reference.
- [x] Build `/case-study` with anonymised identifiers, a separate simulated PMD-only
  branch, participant roles and End-user/MAH-specific questions within one case.
- [x] Demonstrate submitted-to-SMVS contributions and explicitly simulated sharing
  of reviewed findings; no real case publication, access, persistence or delivery.
- [ ] Review the common narrative, participant scope and sharing behaviour before
  implementing the live case/publication and contribution model.


### Focused Connect alternative

- [x] Preserve previous designs and add `/focused`: decision/prevention first for
  resolved A7, with Intelligence, identifiers and contacts collapsed by default.
- [x] Demonstrate one-question-at-a-time A3 flow with optional packshot, progress,
  review/amendment and on-demand conversation; no global feedback banners.
- [ ] Review whether this simpler hierarchy and guided flow should become the
  End-user baseline before merging it with the shared-case/MAH design.


- [x] Add `/compact` as a separate middle-ground Connect proposal: short visible
  Intelligence strip, one action card and two same-page A3 questions; preserve
  previous designs. Review the information hierarchy before selecting a baseline.


- [x] Add `/columns` variant: desktop 1/3 pack/contacts and 2/3 Intelligence/input,
  explicit alert title, unselected Yes/No checks and independent **Root cause not
  on my side** participant assessment; retain previous designs for comparison.

- [x] Refine `/columns`: readable Intelligence, case-evidence Pack Audit Trail card,
  **Your investigation** title, exclusive final finding after checks and consistent
  not-my-side prerequisites/corrective commitment handling. Local simulation only.
- [ ] Review case-specific publication of retained Pack Audit Trail report content,
  audience, version and access audit before live Connect delivery.

- [x] Show an unchecked, optional corrective-measures commitment whenever the End
  User selects own-side root cause in `/columns`, outside optional comments.
- [ ] Connect retained-evidence checks to reviewed, versioned Intelligence message
  templates and structured case projection; preview text remains scenario-authored.

### Connect investigation baseline and follow-up — 2026-11-11

- [x] Record `/columns` as the agreed End-user investigation layout.
- [x] Prototype Connect alert overview at `/alerts` with Action required, All alerts
  and Resolved, End-user/MAH examples and links to investigation details.
- [x] Add a demo Admin settings toggle for Require passkey, off by default.
  The preview simulates sign-in within the current browser tab.
- [ ] Design named-contact invitation and Connect passkey enrolment. Verify
  organisation, location and case access including evidence and revocation.
- [ ] Preview reversible A2/A3 deferral rules for reviewed high-volume locations.
  Preserve cases in the MAH monthly report and verify counts after deferral.
- [x] Preview an open A2 with separate End-user and MAH checks, open A7 and A24
  state investigations, and A52/A68 identifier comparisons in the same Connect layout.
- [x] Record OBP/EMVO follow-up for recurring A32 cases observed by SMVS.
- [ ] Review A54 and unmapped cases internally before defining participant tasks.
- [x] Add the shared RCA summary, Origin and closure audit in Operations.
- [x] Apply the [IMT responsibility and investigation scope](../architecture/Shared-Alerts-Management-End-User-Pilot.md#intermarket-responsibility-and-investigation-scope)
  to participant routing and single or batch closure. Cover foreign-led Swiss-pack
  cases and End-user-only investigations for EU packs scanned in Liechtenstein.


### AMS history and Operations Intelligence — 2026-11-17

- [x] Compact AMS summary in context/RCA; dedicated AMS Hub tab with readable
  event history, complete messages and no report-table configuration controls.
- [x] Refine the evidence-based investigation assistant concept in ADR-006.
- [ ] Define versioned, authorised evidence packages across source tabs.
- [ ] Pilot an explicitly requested, evidence-cited AI proposal with supporting,
  conflicting and missing evidence, next action and human disposition.
- [ ] Specify and validate AI processing, provenance, permissions and audit controls;
  keep configured automatic closure separate from AI advice.


### Catalogue Snapshot field availability — 2026-11-18

- [x] Make reported Product Packs/Active packs, state, OBP and retained source
  identifiers available as optional personal-view columns and SQL conditions.
- [x] Add related Product OBP and retained operational Batch fields to Batch views.
- [x] Preserve existing view keys/default layouts and SAI-owned Swiss names.
- [ ] Review the expanded views locally and deploy the next accepted increment.


### CSV of the current table view — 2026-11-18

- [x] Shared Actions → Download CSV for read-only data tables, including CRM.
- [x] Preserve applied selection/sorting and current visible column order across
  all matching pages; progress, cancellation and no partial files on failure.
- [x] Retain generation receipts and protect the export with staff/origin checks.
- [ ] Review locally and deploy the next accepted increment, including migration 0052.


### Excel view downloads — 2026-11-18

- [x] Download Excel beside CSV; literal identifier/text cells preserve leading
  zeros and long serials while reported Pack counts remain usable numeric values.
- [x] Reuse current view scope/order and retain file-format audit provenance.
- [ ] Review locally and deploy the next accepted increment, including migration 0053.

### Import worker interruptions — 2026-11-25 (CHG-008)

- [x] Reproduce excessive SAI extraction memory and inspect production SIGKILL history.
- [x] Reduce XML tree retention; bound Snapshot staging and publication reads/writes.
- [x] Verify extraction equivalence, multi-page integrity and atomic rollback (511 tests).
- [x] Apply only the three import runtime files with a production rollback backup.
- [x] Confirm a successful production SAI import through the normal persistent queue.
- [x] Verify first-attempt production Snapshot publication for 2026-11-25, including participants.

### Import Run history diagnostics — 2026-11-25 (CHG-009)

- [x] Add expandable, read-only failure explanations and retained pipeline status.
- [x] Distinguish confirmed linkage, time-window context and unknown kill causes.
- [x] Verify diagnostic boundaries, source filters, browser widths and keyboard control.
- [x] Deploy the targeted UI change with rollback backup; verify production rendering.


### CRM relation and integrity experiment — 2026-11-25 (CHG-011)

- [x] Record intended-use requirements in URS-111–113; keep the detailed FRS update pending.
- [x] Isolate local work on `experiment/crm-lookups-integrity`, based on `4f93b93`.
- [x] Add one shared declaration discriminator and typed lookup columns to MAH views.
- [x] Add read-only CRM integrity findings with scoped assessments and record links.
- [x] Reject new duplicate assigned MAH/year records through the declaration import service.
- [x] Complete local automated/browser verification (521 Python tests, three Node tests, multi-page browser export).
- [ ] Owner review of the local trial; no server deployment.

### Structured lookup editor and originating-record return links — 2026-11-25 (CHG-012)

- [x] Separate Lookups from Columns for the existing MAH → Self-declarations lookup.
- [x] Typed conditions (AND/OR), Unique match/Min/Max and explicit output fields;
  preserve legacy views, same-record values, ambiguity and duplicate source protection.
- [x] Explicit return links with source view/section, contact edit/save/cancel context
  and parent-scoped contact Previous/Next; no schema change or production deployment.
- [ ] Owner acceptance of the structured editor, lookup export and return navigation.
- [ ] Reconcile FRS, RA and RTM with URS-111/114 after local trial acceptance.
- [x] Add Agreements as a second independent relation (CHG-014).
- [ ] Consider multiple named definitions per relation. No First/Last without explicit sort.

### Lookup visibility ownership — 2026-11-25 (CHG-013)

- [x] Make Lookups the sole selector for displayed related fields; Columns contains
  fixed MAH fields only. Remove mandatory SD year/Selection result columns.
- [x] Preserve lookup choices during fixed-column reset, apply/save/reload and
  complete-view CSV exports. Show unresolved selection errors in affected cells.
- [ ] Owner acceptance; include revised URS-111 (draft v0.13) in the deferred
  FRS/RA/RTM reconciliation.

### Agreements relation lookup — 2026-11-25 (CHG-014)

- [x] Independent Self-declarations/Agreements configurations in the Lookups tab;
  direct output visibility and fixed-only Columns remain in place.
- [x] Typed signing-date conditions and Min/Max, missing dates/ties, shared contracts,
  original start/termination text, private view persistence, source-record return,
  filtering/sorting before pagination and full-view CSV export.
- [ ] Owner acceptance and deferred FRS/RA/RTM reconciliation of URS-111 v0.14.


### CRM cutover — 2026-11-25 (CHG-015)

- [x] Retire agreed obsolete columns, remove import suffixes and preserve original evidence.
- [x] Unify Contact affiliations across MAHs/End Users/IT Suppliers; keep general
  membership distinct from recipient roles and persist manual unassignment.
- [x] Add stable supplier identities, typed affiliation FKs, migration preview/apply,
  idempotence, audit and integrity findings for unresolved references.
- [x] Preserve CRM values/identities on End User reimport; keep missing/ambiguous
  identity changes subject to review. Protect views using retired predicates.
- [x] Implement consistent private database backup with checksum/manifest, run lock
  and no success marker on failure. Rehearse isolated restore and online migration.
- [x] Record completed production cutover, scheduled backup and production verification;
  see docs/deployment/CRM-CUTOVER-2026-11-25.md (runtime 8e9748d, schema 0054).
- [ ] Owner review of unresolved source affiliations; do not infer roles from membership.
- [ ] Finalise timestamp/derived-field concepts, backup retention/off-site copies,
  recurring restore exercise and proactive backup failure/freshness monitoring.
- [ ] Controlled deletion of obsolete source data after dependency/retention review.
- [ ] Reconcile FRS/RA/RTM with URS-115–117 before a formal validation baseline.


### API Access — snapshot monitoring (CHG-016)

- [x] Combine the five retained API sections into User → API Access without a
  source reimport/schema change or rewriting original values.
- [x] Add combined User-Agent/IP search, API service and source-date scope, saved
  conditions/columns/sorting before pagination and standard CSV/Excel actions.
- [x] Pin the selected successful delivery for investigation/export; show missing
  versus empty sections, filtered observation/client/organisation metrics and
  original-row evidence with contextual return. Exact-snapshot record links only.
- [x] Record URS-118 and source evidence limits; keep WAF events/volumes/URLs,
  destination markets and IP geolocation distinct from snapshot observations.
- [ ] Owner acceptance with an actual Barracuda report/IP; production deployment.
- [ ] Reconcile FRS/RA/RTM before the formal validation baseline.


### Multiple requesting markets — CHG-017 (2026-11-26, local)

- [x] Checkbox-based OR selection, Select all/Clear selection, bounded canonical
  filters and old single-market link/view compatibility.
- [x] Preserve selection before pagination and across saved private views, Alert
  record navigation and multi-page CSV/Excel export scope.
- [x] Label EU as Hub/OBP context and distinguish it from destination markets.
- [x] Keep the page-selection counter when moving Actions into its toolbox.
- [x] Record URS-119 and browser/server verification.
- [x] Owner acceptance and authorised production deployment (`ae86621`); see the
  [deployment evidence](../deployment/EXCEPTIONS-DATES-2026-11-26.md).
- [ ] Reconcile FRS/RA/RTM before the controlled validation baseline.


### Imported Exceptions dates — CHG-018 (2026-11-26, local)

- [x] Successful-import bounds including zero-alert days; namespace isolation,
  empty history, current-UTC cap and explicit coverage-gap caveat.
- [x] Last month / 3 months / year / All shortcuts in Exceptions and Alert Trends.
- [x] Remove the one-year local view limit; preserve explicit dates through
  saved views, record navigation and multi-page exports; native/editor validation.
- [x] Record URS-120 and automated/browser verification.
- [x] Owner acceptance and authorised production deployment (`ae86621`); see the
  [deployment evidence](../deployment/EXCEPTIONS-DATES-2026-11-26.md).
- [ ] Reconcile FRS/RA/RTM before the controlled validation baseline.


### Pack Audit worker feedback — CHG-019 (2026-11-26, local)

- [x] Show worker liveness/environment before and after requesting evidence.
- [x] Distinguish missing/stale worker, normal queue, competing work, retry,
  delayed pickup, running retrieval and unconfirmed processing; retain tasks.
- [x] Reuse Imports liveness; verify read-only refresh/recovery and safe POSTs.
- [x] Record URS-121, automated and responsive browser checks.
- [x] Owner acceptance and authorised production deployment (`9c04152`);
  [evidence](../deployment/PACK-AUDIT-WORKER-2026-11-26.md).
- [ ] Reconcile FRS/RA/RTM before the controlled validation baseline.


### Alert Desk continuation checkpoint — 2026-11-26

- **Production:** CHG-019 installed (`9c04152`); Alert Desk Pilot remains disabled.
- **Local operational pilot resumed:** authenticated Operations `http://localhost:8012`,
  Alert Desk gateway `http://localhost:8014/alerts`, protected loopback API 8015,
  existing SMTP test mailbox `http://localhost:18025` (SMTP 11025). Shared dedicated
  pilot secret lives in local process configuration; no credentials committed.
  No invitations, codes or reminder emails were sent by resuming the services.
- **Local synthetic review:** `http://localhost:8021` is running with its existing
  test cases. No Reset was invoked; fixture sessions renewed for local access.
- **Available:** organisation/contact-scoped invitation and mailbox verification,
  End-user/MAH views and findings, batch findings, participant updates, NMVO local
  Resolve/Reopen and audit/event history, source evidence links and synthetic tests.
- **Response dates:** configured feature exists, 1–30 weekdays. Current local
  effective value = default **3**, with no explicit settings row. Due dates start
  from the request, use Europe/Zurich and count Monday–Friday, not public holidays.
  Reconcile with the documented two-working-day alert-based feedback target before
  business acceptance; do not describe the current setting as an approved SLA.
- **Reminders:** overdue party filters, recipient preview and explicit confirm/send
  exist. Pilot delivery targets the local test mailbox; this is not an unattended
  production reminder service. Owner acceptance of dates/reminders remains open.
- **Next:** CHG-020 comment templates; response-calendar/SLA decisions and acceptance;
  authorised photo upload/live evidence extensions; configured Hub closure/sync;
  FRS/RA/RTM and audit/retention validation. AI Operations Intelligence remains a
  documented proposal, not an enabled source-to-decision model.


### CHG-020 increment A — Optional general comment (2026-11-26, local)

- [x] Comment available for all supported End-user/MAH findings; optional, 1,000
  characters; independent of CAPA and structured findings.
- [x] Retain draft on finding change and submitted comment on reload/amendment;
  show confirmation and existing NMVO finding projection with escaped source text.
- [x] Role/finding round trips, empty/oversized inputs and responsive browser checks.
- [x] Personal named-template storage, verified participant ownership, management
  and insertion (CHG-020 B, local schema 0055).
- [ ] Owner acceptance and FRS/RA/RTM reconciliation; Alert Desk remains local.


### CHG-020 increment B — Personal templates (2026-11-26, local)

- [x] Durable private participant library across cases/session renewal, create,
  rename/edit/remove and safe insertion without sending or overwriting draft text.
- [x] Current verified contact/role/organisation and case access, expiry/revocation,
  optimistic version checks, bounded quota/names/text and atomic audit events.
- [x] Local migration 0055, migration-chain preservation and API/browser checks.
- [x] Restart local gateway/API/test workspace with existing configuration and cases.
- [ ] Owner acceptance and controlled FRS/RA/RTM/CHG-003 reconciliation.
- [ ] Separately decide NMVO closing-note integration; no production rollout.


### CHG-020 increment C — Compact investigation (2026-11-26, local)

- [x] One Templates picker beside Comment, configuration moved to My templates.
- [x] Separate library with exact Alert return; prefill from current comment.
- [x] Same-tab draft preservation with verified owner/session/case scope; retain
  current structured answers when a source/finding revision changes.
- [x] Existing template access/CRUD/audit API unchanged; no schema change.
- [ ] Owner acceptance of implemented layout; FRS/RA/RTM reconciliation.


## CHG-030 — MAH task visibility and My account (2026-11-27)

- [x] Central MAH task policy across lists, detail, templates, submissions and bulk.
- [x] My account tab with optional setup and contextual reauthentication.
- [x] Local regression coverage (624 tests) and lint checks.
- [ ] Owner acceptance of MAH task allocation and My account on actual devices.
- [ ] Trusted own-Hub client mapping, if later required; no market-based inference.
- [ ] Formal QMS baseline approval; this remains a pilot increment.


## CHG-031 — Findings, measures and participant evidence (2026-11-27)

- [x] Direct MAH A2/A3 findings, optional comment and explicit measures status.
- [x] Preserve End User alert-specific batch/serial comparison and error choices.
- [x] Independent source-bound participant files and NMVO retrieval, schema 0058.
- [x] Local regression and Chrome checks; controlled TEST rollout prepared.
- [ ] Owner acceptance of simplified MAH flow and evidence visibility.
- [ ] Review further End User questions separately for each alert type.
- [ ] Specify and validate outbound AMS Hub status/message/file integration.


## CHG-032 — QA security assessment (2026-11-28)

- [x] Add English [SAR-001](../validation/SAR-001%20Security%20Assessment%20Report.md)
  and retain the original machine-readable evidence without access tokens.
- [x] Link the validation plan, risk assessment, traceability and change register.
- [x] Distinguish owner-reported separate production environments from shared-host
  TEST observations and the two different public gateway components.
- [ ] Assign reviewers/approver and record finding disposition or risk acceptance.
- [ ] Verify production exposure/aliases, Connect-to-Operations API allow-list,
  direct database denial, secret separation and actual runtime privileges.
- [ ] Plan and verify applicable SR28-01–07 remediation; no fixes included here.


## Deferred UI improvements — AMS Hub status wording (2026-12-04)

Owner requests recording these changes for a later bundled UI update; do not
implement or deploy them yet. Additional findings may be added before that update.

- [ ] Rename **Hub closure · PRD** to **AMS Hub status · PRD** wherever an
  observed alert status is displayed.
- [ ] Display the returned status directly, e.g. **New**, instead of **New
  observed**; show the read-only lookup time separately.
- [ ] Clearly distinguish alert status, investigation history/messages and local
  completion. **New** does not mean a new message; a local completion does not
  change AMS Hub status. Retain unavailable/not-found and historical-evidence
  distinctions; never imply a status or closure without matching Hub evidence.
