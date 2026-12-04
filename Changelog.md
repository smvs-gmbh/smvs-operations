# Changelog

Entries distinguish deployed pilot changes from development-only increments.
Pilot checkpoints and requirements drafts do not constitute an approved QMS
baseline. Detailed scope/evidence: [change register](docs/validation/CHANGE-REGISTER.md).

## 2026-11-30 — manual response to an existing declaration invitation

- Add Record/Edit manual response for open imported invitations; retain original
  source/billing evidence and protect billed records, MAH/year and stale versions.
- Duplicate creation offers a populated confirmation form and existing-record
  links. Saving is explicit; calculate the annual fee afterwards through Actions.
- Source-only correction; no schema, customer-data or mail migration.

Installed in DEV/TEST (`60f8ba0d`) and targeted PROD (`effb4486`), with
44 relevant tests passing locally and on both servers. Existing data and runtime
configuration are preserved. Sintetica 2025 pending-response form verified read-only.

## 2026-11-30 — manual self-declarations available in PROD

Targeted production application `7b159152` adds CHG-045 on the existing 0058 line,
using migration `0058_manual_declarations`. Existing participant authentication,
Hub settings and Connect are retained. 656 local / 652 hosted tests pass, with
four known SQLite exclusions; 440 source hashes, 80 table counts and 39 protected
value projections are verified. All 612 declarations/85 drafts are preserved.
Temporary migration access is removed; no invoice/email/test record was created.
See docs/deployment/MANUAL-DECLARATIONS-PRODUCTION-2026-11-30.md.

## 2026-11-30 — manual self-declarations and explicit calculation (CHG-045)

- Add manual creation/editing with MAH/year duplicate protection and entry provenance.
- Actions → Calculate annual fee retains the net CHF result, inputs, operator and
  tariff version. Manual edits invalidate the current result and preserve history.
- Preserve imported source/billing values. Schema 0061; no Tally intake or invoices.

CHG-045 installed in DEV/TEST from `fdf8b9ed`, schema 0061. 680 local and 68
isolated hosted tests pass; 734 source hashes and all 80 old-column data-table
fingerprints are verified. Browser and rolled-back TEST MySQL checks confirm
creation, fee calculation and correction history. Existing data/configuration
remain; no persistent test declaration, invoice or email was created. PROD unchanged.

## 2026-11-30 — complete original-data view for partial demo payloads

- Include available retained exception fields when the original JSON lacks a key.
  Label these rows explicitly; retain raw values, nulls and role-based redaction.
- Shared inline/separate tables; no invented data, source rewrite or migration.
  DEV/TEST only; deployed verification follows in CHG-044.

Correction installed on DEV/TEST from `49240206`: 134 local Investigation and
49 isolated hosted tests pass; 729 source hashes, 81 unchanged table fingerprints
and unchanged runtime configuration verified. Reported DEMO-A7-1 now has 11
shareable rows, including ten labelled retained fields. Source JSON is unchanged.

## 2026-11-30 — grouped pack evidence and Location/PLU (CHG-044)

- Group pack identity, submitted/stored values and attempted operation. Add country
  flags, own Location names and a privacy-preserving PLU summary.
- Keep foreign Locations anonymous. PLU equality requires location and market
  evidence. Original data shares an escaped two-column table and role allowlist.
- DEV/TEST source-only update; schema 0060, source evidence and PROD unchanged.

CHG-044 installed on DEV/TEST from `d1a45ccf`: 667 local and 46 isolated hosted
checks pass, 729 source files verified and 81 table fingerprints preserved.
Desktop/mobile and actual HTTPS asset/version/refusal checks pass. Configuration,
schema and PROD are unchanged; no external mail sent.

## 2026-11-30 — compact pack details

- Display the twelve owner-selected pack fields. Keep transaction/API/intermarket/
  manual-entry data in Original data; operation code accompanies Alert explanation.
  Display only; no source, scope, configuration or schema changes.

## 2026-11-30 — original NMVS details and shared footer (DEV/TEST)

- CHG-043: Show original operation-code eventMessage as Alert explanation; separate
  actual supporting evidence. Extend pack details and add role-scoped Original data.
- Shared slim address/build-version/copyright footer on active Operations, Alert
  Desk and Connect pages. Public package isolation preserved; no schema migration.
- Final app bc75b393 is installed in DEV/TEST, schema 0060 unchanged. 727 source
  hashes and 81 unchanged table fingerprints verified; runtime configuration retained.
  661 local / 40 hosted isolated tests pass; desktop footer 37 px, mobile checked.
- Production unchanged. Connect footer is implemented and packaged, not published
  to production. See the executed CHG-043 checkpoint for scope and evidence.

## 2026-11-29 — passkey onboarding, scan entry and Hub closure (DEV/TEST)

- CHG-040: Email invitations grant setup-only access. Returning participants use
  passkeys; Operations can reissue setup or explicitly reset access with a reason.
  Schema 0059 invalidates old sessions and preserves existing passkeys.
- CHG-041: VerifyIt history opens the exact Alert Desk case after independent
  sign-in and location checks. Missing/delayed cases have a neutral retry view.
  VerifyIt authentication integration remains a separate package.
- CHG-042 / CHG-002: Opt-in, audited background Hub closure reconciliation,
  retained observations and a review task on external reopening. Schema 0060.
  No Hub/NMVS writes, no pack release and no automatic batch-peer closure.
- Application `8116da5`, schema 0060, is installed in DEV/TEST. TEST UAT Hub
  reconciliation is active; 721 source hashes and 75 business-data projections
  verified. Existing passkeys/mail configuration/contacts preserved; old sessions
  invalidated. 658 local and 46 isolated hosted checks pass, plus seven iOS tests.
- VerifyIt client is built/tested in its development working tree; no phone/app-store
  installation. PROD unchanged. Executed boundaries/evidence: change register.

## 2026-11-26 — Alert Desk on shared synthetic TEST

- CHG-021: Runtime `42f85d6`, schema 0055, on a separate Operations store/processes
  beside VerifyIt. Public participant HTTPS at the node hostname; staff Operations
  stays private through an authenticated tunnel. Capturing mail only.
- Six synthetic alerts; real HTTPS participant verification, findings/comments and
  private template checks passed. VerifyIt's 17 tables/data, vhost and release
  unchanged. 632 source hashes verified; PROD unchanged.
- 586 local tests pass. Hosted: 582 pass, four SQLite downgrade cases excluded
  after documented platform failures. Formal protocol/restore/timing/mail acceptance
  remain open. [Deployment evidence](docs/deployment/ALERT-DESK-TEST-2026-11-26.md).

## Unreleased — Alert Desk TEST preparation

- CHG-021: Prepared deployment/access comparison and a 20-case validation protocol
  with traceability, expected outcomes, evidence and open timing-policy decision.
  Reconcile local templates and planned hosted controls in draft FRS/RA/RTM.
- Initial preflight identified VerifyIt; owner subsequently confirmed shared TEST.
  See the dated deployment above for the actual installed scope.

## Unreleased — hosted Alert Desk TEST candidate

- CHG-021: Owner confirmed shared TEST and selected public participant access.
  Add explicit TEST enablement, configurable origins/links, secure gateway checks,
  command ceiling and synthetic-data banner; production remains disabled.
- Separate service runner, private capturing SMTP and guarded synthetic seed.
  Initial Operations staff route remains private through an authenticated tunnel.
  No external test email is enabled; rollout evidence is in the dated entry above.

## Unreleased — compact participant template navigation (local)

- CHG-020 C / URS-122: Templates picker beside Comment; create/edit/delete move to
  My templates with exact case return and prefill from the current comment.
- Preserve unsent same-tab answers; scope snapshots to verified session/case, retain
  only the comment if the case changed. Existing template API/audit and schema 0055
  unchanged. No production rollout.

## Unreleased — optional general Alert Desk comments (local)

- CHG-020 A / URS-122: Optional Comment for all supported End-user/MAH findings,
  including progress updates. Retain drafts on finding changes and comments on
  confirmation/reload/amendment; existing 1,000-character bound and CAPA rules.
- Personal named templates remain planned. No production deployment.

## Unreleased — personal Alert Desk comment templates (local)

- CHG-020 B / URS-122: Verified participants can create, reuse, rename/edit and
  remove private named templates. Insert preserves draft text and does not send.
  Stable ownership, stale-version checks and transactional history; prior comments
  remain unchanged. Local schema 0055 adds template/event tables.
- Local pilot services updated; no production schema or Alert Desk rollout.

## 2026-11-26 — Pack Audit worker feedback (pilot server)

- CHG-019 / URS-121: Show environment and recent worker heartbeat before/after a
  Pack Audit request. Distinguish missing worker, normal/delayed queue, competing
  work, retry and running/unconfirmed processing. Preserve queued work and reports.
- Shared Imports liveness; read-only refresh. Targeted runtime `9c04152`, schema
  0054 unchanged. 547 candidate tests and production verification passed; 399 source
  hashes and existing records verified. [Deployment evidence](docs/deployment/PACK-AUDIT-WORKER-2026-11-26.md).

## 2026-11-26 — Exceptions markets and dates (pilot server)

- CHG-017/018, URS-119/120: Multiple requesting markets and imported-period date
  bounds with Last month / 3 months / year / All. Whole retained history works
  across views, Alert navigation and exports; other conditions remain applied.
- Targeted runtime `ae86621`, based on previous CRM baseline `8e9748d`; unchanged
  schema 0054. API Access and Alert Desk Pilot remain local.
- 538 candidate tests passed; production verification confirms 398 source hashes,
  login protection, 2025-01-01–2026-11-26 date bounds and unchanged 22,235 Alerts
  and existing CRM records. [Deployment evidence](docs/deployment/EXCEPTIONS-DATES-2026-11-26.md).

## Unreleased — API Access (local pilot)

- CHG-016: User → API Access combines the five already imported snapshot API
  sections. Correlate User-Agent/IP with organisations, locations, clients, last
  requests and API services; use saved views and exact-scope exports. Retain
  source-row evidence, fixed snapshot scope and explicit WAF evidence limits.
  URS draft v0.16 / URS-118; no database migration or production deployment.

## 2026-11-26 — production Exceptions history (operational data)

- Extend accepted history to 2025-01-01 through the current UTC day using native
  chunked backfill/gap recovery. Verified 694/694 complete days, 22,235 distinct
  Alerts, original 6,519 retained and no duplicate source Alert IDs. No application
  deployment, schema or schedule change.
- Record source-market/SAI interpretation and complementary report limitations in
  [the operation evidence](docs/validation/evidence/2026-11-26-exceptions-backfill.md).

## 2026-11-25 — deployed CRM pilot cutover

- CHG-015: Clean CRM column labels/catalogues; unify durable general Contact
  affiliations with separate SPOC/Alert roles and protected manual changes. Add
  stable supplier identities, schema 0054, idempotent source reconciliation and
  relation audit/review findings. Protect maintained CRM values on reimport and
  block saved views using retired predicates until explicitly corrected.
- Consistent private database backups with checksums, completion manifests and
  overlap protection; isolated restore/migration rehearsal. URS draft v0.15,
  URS-115–117. Runtime `8e9748d`, schema 0054; daily 01:30 UTC database backup.
  Production restore, migration and CRM rendering verified; 15 source references
  need integrity review. [Deployment record](docs/deployment/CRM-CUTOVER-2026-11-25.md).
  Formal validation reconciliation remains open.

## CRM relation/integrity increments (included in the cutover above)

- CHG-014: Add an independent Agreements lookup beside Self-declarations, with
  typed signing-date comparisons/Min/Max, selected agreement fields, source-MAH
  return links and consistent full-view exports. Preserve missing values, ties
  and imported start/termination text. URS draft v0.14; local development only.


- CHG-013: Lookups alone controls displayed relation fields; Columns lists fixed
  MAH fields only. SD year and Selection result become optional. Fixed-column
  reset preserves lookup choices; saved views and exports use the same selection.
  URS draft v0.13 refines URS-111. Local feedback correction; no server deployment.


- CHG-012: Separate Lookups tab with structured AND/OR conditions, Unique match,
  Min/Max and output projection for MAH Self-declarations. Add explicit source-record
  return links and parent-scoped contact navigation. Existing trial views remain
  readable; no migration or production deployment. URS draft v0.12, URS-111/114;
  detailed FRS/risk/traceability reconciliation and owner acceptance remain pending.


- CHG-011: MAH self-declaration lookup selection and typed view columns; read-only
  CRM Data integrity findings; import guard against new duplicate assigned MAH/year
  records. Branch `experiment/crm-lookups-integrity`; no server deployment.
- URS-111–113 recorded in draft v0.11. FRS/risk/traceability update and acceptance
  remain explicit follow-up work. Existing historical records are not repaired.

## 2026-11-25 — Pilot server corrections

Source checkpoint: `f9513549b514f7c2aabcf8219090ab03488e1990`.

- **CHG-008:** Reduce SAI XML extraction memory, bound Snapshot staging and
  product/batch publication reads/writes, and retain atomic rollback. Successful
  server imports published the 2026-11-25 Snapshot and participants.
- **CHG-009:** Add expandable failure details to Import Run history, including
  safe diagnostic explanations, identifiers, recorded source/processing stages
  and explicit uncertainty for unrecorded termination causes.
- Both changes were applied as targeted pilot-server repairs with rollback
  backups, then reconciled into Git. This is a recorded exception to the
  development-first workflow now established in the [pilot record](docs/deployment/PILOT-2026-11-25.md).

## 2026-11-25 — Development pilot consolidation (not deployed)

- **CHG-005:** Make retained Catalogue Snapshot fields, including reported active
  Pack counts and OBP, available in table views and filtering.
- **CHG-006:** Download current table views as CSV with access/origin checks,
  complete matching-page collection and generation receipts.
- **CHG-007:** Download typed Excel files, preserving identifier leading zeros
  and precision; retain numeric Pack counts where faithful.
- Local schema: `0053_table_export_format`; deployed server remains at `0051`.
  Migrations `0052`/`0053` and these features are not part of the server repairs.
- Preserve URS/FRS working document revisions and diagrams as unapproved drafts.
  Consolidate the development workflow, change history and validation evidence.

## 2026-11-17 — Operations pilot release

- Consolidate Import, Catalogue, Exceptions, Users, Reports, CRM, Workflows and
  Settings, read-only AMS Hub evidence and validation drafts.
- Deploy application source `eee48a6d4007a4ef511a9dd68f3468da958b9bf5`, with
  documentation close-out `a697f75`. Apply schema through `0051_crm_record_notes`.
- Alert Desk Pilot remains a local feature; server activation and synthetic
  workspaces remain excluded. See [release evidence](docs/deployment/RELEASE-2026-11-17.md).

Earlier development history remains available in Git; this file does not claim
to reconstruct every earlier change retrospectively.


## Unreleased — hosted TEST mailbox correction

- CHG-021 D: Correct Open test mailbox to the private TEST server inbox. List and
  escaped message/code view require TEST enablement and authorised Operations
  staff; participant/public/production access remains unavailable. Existing
  invitations and captures are preserved; no external mail or schema change.

CHG-021 D deployed on TEST as `e71fd98`, schema 0055 unchanged. Captured invitation
is available in the authenticated Operations mailbox; existing passkey/invitation
and messages preserved. 32 focused tests and hosted access/refusal checks pass.

## Unreleased — End User requesting Location ownership

- CHG-022 / URS-123: End Users see only alerts from a currently assigned requesting
  Location. Remove organisation-only and reviewed foreign-export access fallbacks.
  Lists, direct views/templates, findings/batches and notification routing share
  the check. Prior pack changes grant no access; MAH/NMVO scope remains separate.
- Preserve fixtures and retained findings. The locally originated A24 demo remains
  visible because its requesting Location belongs to Test pharmacy.

CHG-022 deployed on TEST as `1198796`, schema 0055 unchanged. 589 local tests pass;
native MySQL scope excludes foreign export-attributed A7s and retains four actual
own-location cases. MAH retains six; existing data/passkeys/sessions unchanged.

## Unreleased — End User A24 investigation

- CHG-023 / URS-124: Own-location A24 supports findings, comments/templates and
  CAPA through the existing attributed workflow. No upload/identifier questions,
  pack-state change, batch command or automatic closure.
- Preserve the local A24 example and add a separate foreign-requester fixture
  with an earlier own-location action. Foreign read/write access remains denied;
  MAH A24 input remains outside this increment.

CHG-023 deployed on TEST as `3df4191`, schema 0055 unchanged. Own A24 is editable;
separate foreign A24 is inaccessible to End User. Native transactional checks pass;
existing records/sessions preserved and no real mail/pack operation performed.

## Planned — combined investigation history

- CHG-024: Record the gap between the local-decision Audit trail and expected
  participant/Hub Case history. Participant findings already persist separately;
  Hub history remains live-only and needs retained source observations. No
  implementation/deployment or audit-completeness claim in this planning entry.


### 2026-11-26 — CHG-025 TEST email preparation

Add controlled SendGrid transport, shared dynamic template assets, protected
configuration example and private delivery history (schema 0056). Capture stays
the default; real external delivery requires private key/template activation.
No production change or completed end-user delivery validation is claimed.

CHG-025 installed on shared synthetic TEST as runtime `614524d`, schema 0056.
Both approved contact addresses updated with version-based access invalidation;
findings/templates/passkeys preserved. Capture remains active, key/template ID
and real external delivery acceptance pending. PROD unchanged.

2026-11-26 17:18 UTC: configured TEST SendGrid with the owner's protected key/template
and activated the two-recipient allowlist; API/portal restarted. Source/schema
unchanged. No invitation was sent by activation; first inbox/code validation pending.
Development stays in capture mode; PROD unchanged. Email languages are deferred.


### 2026-11-27 — CHG-026 Owner-supplied product logos (local)

Use the supplied wide Alert Desk PNG in participant access/list/case/template
headers and NMVO previews. Retain the narrow variant as an available brand asset.
Use the supplied Operations PNG in the sidebar and sign-in page, on a white CSS
surface. Preserve original image bytes/proportions and accessible image text.
Serve only named public brand files; Alert Desk CSP permits same-origin images
while keeping default-src none and existing authentication/no-store controls.
Local workspace supports the same assets. No schema, workflow, mail template or
hosted TEST/PROD change.

Verification: 39 targeted investigation/workspace/hosted-origin tests passed;
Ruff and diff checks passed. Chrome desktop and emulated 390 px mobile previews
verified loaded artwork and no horizontal overflow on the access page; local
Operations sign-in visually checked. Input hashes match repository copies.


### 2026-11-27 — CHG-027 TEST invitation template preparation

Prepare single-destination HTML/plain-text SendGrid template with hosted Alert Desk
logo; add message_text while retaining legacy message for existing active versions.
The invalid workspace URL observed in the email is not produced by the application.
Template replacement needs the SendGrid UI (runtime key has no template rights).
A24 MAH behaviour awaits owner decision based on EMVO guidance.


### 2026-11-27 — CHG-028 Conditional MAH A24

A24 MAH view now explains its informational status. A scoped NMVO request or an
explicit own-cause declaration enables progress/findings/comments/CAPA. Current
source and organisation are checked; existing access/closure rules stay in force.
No pack transaction, automatic mail, schema migration or fixture reset.

CHG-026/027/028 installed on synthetic TEST as runtime `c20f2f1`, schema unchanged
0056. Logos and conditional MAH A24 workflow verified; existing CRM addresses,
findings, sessions/passkeys and SendGrid configuration preserved. Corrected email
template assets await owner activation in SendGrid UI because the Mail Send key
has no template permissions. No external messages sent by rollout; PROD unchanged.


### 2026-11-27 — CHG-029 Participant sign-in

Permanent email-first Alert Desk entry with passkey or fifteen-minute single-use
Magic Link, using the existing SendGrid template. Account access provides fresh-proof
passkey enrolment/revocation and sign-out. Keep invitations/CRM scope separate from
authentication, revalidate grants, and retain existing findings and legacy sessions.
New eight-hour multi-device sessions are independently revocable; direct email
navigation uses a Lax access cookie with exact-Origin POST checks. Schema 0057
retains hashed auth tokens/sessions, public-key records and audit evidence.

CHG-029 installed on synthetic TEST (schema 0057); both approved real contacts
and existing SendGrid configuration retained. 621 local tests, 44 hosted targeted
checks and native TEST-origin cryptographic authentication checks passed. Test
writes rolled back. Final archive synchronised to local/remote Git HEAD after
recording deployment evidence. No external mail sent by rollout; PROD unchanged.


## CHG-030 — MAH task visibility and My account (2026-11-27)

Default MAH scope is A2/A3/A52. A7/A24/A68 require a matching current-source
NMVO request or attributed own-side evidence; all list/detail/template/write paths
share the policy. Supersedes the earlier default informational A24 display.
My account is a participant tab with read-only identity, compact sign-in methods,
optional passkey setup and confirmation back in cases. Fresh proof is prompted
only for protected changes. Schema remains 0057; existing credentials, findings,
contacts and mail template/configuration preserved. Local suite: 624 passed.
Controlled TEST rollout/evidence: docs/deployment/ALERT-DESK-MAH-ACCOUNT.md.
PROD unchanged; owner acceptance remains open.

CHG-030 installed locally and on synthetic TEST; 46 hosted checks and native
MySQL/TEST-origin authentication and MAH request guards passed. Browser flow
verified with a virtual authenticator and desktop/mobile screenshots. Protected
backup and all-table preservation checks completed. Final documentation-only
archive aligned with local/remote Git and all four TEST process working directories.


## CHG-030 B — Guided MAH upload outcome (2026-11-27)

Explain the prerequisite for disabled MAH upload outcomes next to the finding
selection. The hint follows batch/serial checks and Other issue on my side;
participants can see how to amend progress to a justified not-my-side finding.
Existing outcome validation, explicit choice and stored findings remain unchanged.
Local preview/workspace regressions: 25 passed. Schema remains 0057; development
and TEST only. Deployment/process/data-preservation evidence is stored privately
under `evidence/upload-guidance-*` on TEST.


## CHG-031 — Findings, measures and participant evidence (2026-11-27)

MAH A2/A3 now starts with the three investigation findings, without upload
questions or error classification. Own-side findings require Open/In progress/
Implemented measures; comment is always optional. End User A2/A3 retains specific
printed batch/serial checks and error categories. Existing findings remain intact.
Optional participant attachments are independent of findings/comments, retained
per alert and current source, visible to own organisation/role and NMVO staff.
Schema 0058 adds the protected evidence table; no automatic closure or Hub write.
627 local tests pass; Chrome checks direct findings, empty comments, measures,
independent uploads, role isolation and mobile layout. Development and TEST scope;
production excluded. See docs/deployment/ALERT-DESK-FINDING-FIRST.md.

CHG-031 installed in development and synthetic TEST on schema 0058. 95 hosted
checks and native MySQL 5 MiB boundary/ownership/replay tests passed; native writes
rolled back and all 80 table fingerprints restored. Protected backup and unchanged
existing-data/configuration checks completed. Final source archive reconciled with
local/remote Git and all four TEST processes. No external mail or PROD changes.


## 2026-11-28 — CHG-032 English QA security assessment

Add SAR-001 as an internal English draft security assessment, linked from VP-001,
RA-001, RTM-001 and the change register. Preserve original SR28 findings/evidence
and distinguish TEST/development observations from the owner's separate production
Connect, Operations and database environments. Connect is the primary intended
public entry; actual private API, network and privilege boundaries require
production-specific verification. No remediation, application/configuration change,
new attack execution or deployment; review and risk disposition remain open.


## 2026-11-28 — Production release preflight (CHG-033)

- Record read-only Operations/Connect/DB inventory and bounded public/private network checks.
- Confirm SR28-08: both Connect nodes reach the private DB on TCP 3306; document a persistent firewall change specification preserving provider and database peers.
- Add SAR-001 v0.2 preflight addendum and secret-free evidence. Prepare committed candidate archives locally; production split-node Alert Desk support, backup/migration and activation remain pending. No live configuration or application change.


## 2026-11-28 — Production Alert Desk boundary preparation (CHG-034)

- Add explicit default-off production enablement, independent participant credentials on the existing private TLS API, and verified fixed-target gateway configuration.
- Bound admission per trusted edge source; unknown email requests no longer consume shared eligible-mail quota.
- Prepare a minimal participant gateway builder, launcher and proxy/service examples; production mail retains the existing template and approved-recipient controls without TEST labelling or capture fallback.
- 641 development tests passed. Server migration, template review, staged installation and activation remain separate deployment steps.

- CHG-034 staging follow-up: 32-file gateway package privately staged and smoke checked on Connect; original 399 Operations hashes verified; protected source/config and consistent DB backup completed, checksum/gzip checked, restore not rehearsed. Shared-template production flag preserves older TEST notices; 12 mail tests pass. SendGrid template read is denied (403), so active-template confirmation remains pending. No public activation or migration.

## 2026-11-28 — Production activation candidate (CHG-035)

- Owner confirms shared-template readiness and existing SendGrid access reuse.
- Record bounded production rollout scope, additive migration and rollback plan; retain existing business data and private registration controls.
- Update DEV certifi to 2026.11.20, enforce its patched minimum and retain tested Operations constraints. Full local suite: 641 passed. Execution evidence remains pending.


## 2026-11-28 — Operations and Alert Desk live on PROD (CHG-035)

- Installed `8951969`, schema 0058; public participant entry is `https://connect.smvs-gmbh.ch/alerts`. Existing registration routes/source and private staff authentication preserved.
- Preserved original data-table counts and protected fingerprints; temporary migration user removed. Independent gateway lifecycle and bounded private TLS API verified.
- Local 641 tests pass; hosted 637 pass with four explicit old-SQLite exclusions. Sandbox mail API returns 200 without delivery; real invitation/passkey acceptance remains pending.
- Retained verified backups/rollback evidence. Direct MySQL paths blocked, but ProxySQL paths still require the same two Connect source denies; remaining security findings remain open.


## 2026-11-28 — Isolated production smoke dataset (CHG-036)

Owner-authorised additive fixture: Effective Medicines Switzerland [SMOKE], Swift
Pharmacy [SMOKE], three internally coded products and eight exceptions. Preserve
real CRM assignments, SAI records and current publication pointers. Apply existing
MAH/Location rules, label synthetic views and block NMVS/Hub retrieval. No grants,
sessions or emails created by the seed. Source-only change on schema 0058; see
docs/deployment/PRODUCTION-SMOKE-DATA-2026-11-28.md for verification and reversal.

CHG-036 installed on PROD from `e5cc5887`; schema remains 0058. Native isolation,
role/Location visibility and replay checks passed. Original 44-table preservation
checks and 38 fingerprints match. Scoped smoke overview and invitation directories
are ready; no invitations or mail sent. DEV 646 tests and five hosted tests pass.


## 2026-11-28 — Consistent participant workspace (CHG-037)

Use one six-link navigation across cases, personal templates and My account.
Templates share the case-list header, workspace width, typography and controls.
Account API includes the server-derived synthetic organisation marker so the
SMOKE banner remains visible on My account; empty template lists retain context.
Keep TEST environment notices distinct. Development preview CSS assets remain
explicitly allowlisted. Source-only schema-0058 update for DEV, TEST and PROD.

CHG-037 installed on DEV, TEST and PROD from `7345a71d`; source hashes and
existing data/configuration verified. 646 local tests pass; desktop/mobile menu
and banner checks pass. No schema or external mail change.


## 2026-11-29 — Visible email sign-in feedback (CHG-038)

Place sign-in status directly inside the active sign-in panel. Show Sending…
while the request runs, prevent duplicate submissions, focus the highlighted
Check your inbox confirmation and offer Request another link afterwards. Retain
the email address for review. Keep the same neutral response for known/unknown
addresses. Errors, including expired-link confirmation, remain visible and retryable.
19 participant-login regressions and Chrome desktop/mobile mock-request checks
pass. Frontend-only change; schema, mail templates and authentication are unchanged.

CHG-038 installed on DEV, TEST and PROD from `7256e053`. Public frontend bytes
match committed source; existing data/configuration verified unchanged.
19 local and 19 hosted login tests and desktop/mobile browser checks pass.


## 2026-11-29 — Dropzone attachments and visible sign-in throttling (CHG-039)

Add multi-file drop/select, local PNG/JPEG previews, paste, mobile camera capture,
remove-before-upload and per-file progress/retry. Preserve existing five-file/5 MiB
server validation, role/source ownership and idempotent submission keys. Preview
images use local blobs only; CSP adds blob: to img-src, without widening other
directives. No schema or dependency change.

Own-address PROD investigation found five link requests against the existing
three-per-15-minute budget: three accepted by the mail API and two silently
suppressed. Keep that budget; return a membership-neutral 429/Retry-After when
exhausted and show the remaining wait instead of a green confirmation. Known and
unknown addresses receive the same rate response. Standardise magic-link heading
and mail instruction to Open Alert Desk; MFA/session policy is unchanged.

646 application tests pass; 35 targeted attachment/authentication/hosted-mode
checks pass. Chrome desktop/mobile verifies real local uploads, clipboard/drop,
size/count boundaries and idempotent retry after a lost acknowledgement. No real
mail or hosted participant sessions created by these checks.

CHG-039 installed on DEV/TEST/PROD from `1a6d2cb1`; source/CSP and existing data/
configuration checks pass. TEST: 35 hosted checks, 80 tables preserved. PROD:
36 protected tables preserved. No schema, MFA/session policy or SendGrid setting
change; no real acceptance-test mail sent.


## 2026-11-30 — display package installed on PROD

Targeted application `4d800cef` now serves Alert explanation, grouped pack data,
country flags, permitted Location/PLU, fuller Original data and the shared footer
on Operations, Alert Desk and Connect. Schema/authentication/Hub policy remain
unchanged. Nginx config `b55b7cc0` allows the exact footer CSS route (development
counterpart `963c802`). 670 local / 666 hosted tests pass with four known SQLite
migration exclusions. Source/configuration/data preservation and actual HTTPS
version/footer/access checks pass. Deployment/rollback evidence:
[display package](docs/deployment/DISPLAY-PACKAGE-PRODUCTION-2026-11-30.md).


## 2026-11-30 — targeted PROD passkey-onboarding candidate

Prepare passkey-only return sign-in, setup-only invitations and audited Operations
recovery, excluding Hub/VerifyIt. Target schema 0063_merge_passkey_manual preserves
the manual-declaration branch. Qualification/deployment evidence follows.


## 2026-11-30 — passkey onboarding installed on PROD

Targeted application `45074a7c` and schema `0063_merge_passkey_manual` now provide
setup-only invitations, passkey-only return sign-in and audited Operations
recovery. Old proofs are invalidated; 37 table fingerprints, business row counts,
612 declarations and 85 drafts are preserved. Temporary TLS migration accounts
are removed and runtime configuration/grants retained. 671 local / 666 hosted
checks pass (five SQLite-platform cases excluded on the host). Actual public
retired-link refusal and protected staff recovery rendering pass. No external
mail; the operator must issue setup invitations for the existing two keyless
PROD contacts. Hub/scan/VerifyIt remain outside this release.
See [deployment evidence](docs/deployment/PASSKEY-ONBOARDING-PRODUCTION-2026-11-30.md),
including the recovered pre-migration attempt and forward-repair-only boundary.


## 2026-11-30 — accurate required-passkey status on PROD

Show Passkey setup required for historical mailbox acceptance without a current
key. PROD staff UI `c8ddbdd9`; 36 hosted regressions and source/data/configuration
checks pass. No authentication, schema, invitation or session change.


## 2026-12-01 — configurable automatic local A7 rule (CHG-046)

Add admin-configured Export/Destroy automatic local completion with optional
market/code/time/audit filters, fixed original-event/PLU proof, manual-work
exclusions and retained versioned decisions. Bounded local workers make no Hub/
NMVS call; foreign cases complete local support only. Add additive, idempotent
DEV/TEST and targeted PROD migration paths. Deploy inactive; activate through
saved configuration. 723 local tests and native browser journey pass; deployment
results follow in the change register.


## 2026-12-01 — automatic A7 rule installed, inactive

DEV/TEST d87e901 and targeted PROD Operations 0c3fa9e now provide the configurable
automatic local Export/Destroy rule. Existing investigations/data/configuration
are preserved. PROD-hosted qualification: 708 passed, five known platform cases
deselected; TEST: 74 passed. No rule activated or case completed by deployment.
See [executed deployment evidence](docs/deployment/AUTOMATIC-A7-2026-12-01.md).

## 2026-12-01 — exception-rule configurator (CHG-047)

Add versioned typed exception rules with AND/OR groups, field comparisons and
PLU-to-alert intervals, full retained-data preview and protected local actions.
Transfer legacy A7 settings without replacing its decision/audit history. A2/A3
remain manual. DEV/TEST qualification and rollout evidence follows; PROD remains
a separate authorised package.


## 2026-12-01 — rule configurator installed in DEV/TEST

Application ac2dc2f and schema 0067_exception_rules are installed. TEST qualification:
113 passed, MySQL rollback audit/idempotency passed, data/configuration unchanged.
No saved rule enabled by installation; PROD unchanged. See
[deployment evidence](docs/deployment/EXCEPTION-RULE-CONFIGURATOR-2026-12-01.md).

## 2026-12-01 — local closing notes and PROD rule configurator candidate

Add optional per-rule local Closing Notes with exact revision/decision/audit
retention, escaped RCA/audit display and preview. Existing snapshots stay valid.
Prepare the generic configurator for targeted PROD; Hub writes await IQE testing.
DEV/TEST and production qualification/deployment evidence follows under CHG-048.


## 2026-12-01 — local Closing Note and configurator installed on PROD

Targeted Operations e3618f3 now provides generic exception-rule configuration and
optional versioned local Closing Notes. Exact decision/audit storage and RCA display
qualified in TEST first; 751 hosted PROD tests passed (five known platform cases
deselected). Existing data/configuration preserved; no rule activated. Hub writes
remain deferred to IQE. See [deployment evidence](docs/deployment/LOCAL-CLOSING-NOTE-PRODUCTION-2026-12-01.md).

## 2026-12-01 — separate local and Hub completion evidence (CHG-049)

Show local case completion independently from read-only Hub observations. Missing
checks remain Not verified; show lookup time and historical evidence provenance.
Retain local Closing Note/rule linkage and mark future Hub-reason mapping as not
reviewed. No Hub write, rule activation or existing-decision rewrite.


## 2026-12-01 — separate completion evidence installed on PROD

Operations 12ff0d4 now distinguishes local completion from observed Hub closure
and shows pending reason mapping for retained local notes. No schema/policy change.
765 local / 760 hosted PROD tests pass (five platform exclusions). Installed views
and preserved data/rule progress verified; no saved PROD rule was found or activated.
See [deployment evidence](docs/deployment/COMPLETION-STATUS-2026-12-01.md).

## 2026-12-01 — explicit Activity reporting periods (CHG-050)

Add Month, Quarter, Half-year and Year selection alongside rolling/custom ranges.
Display exact UTC dates; compare completed periods with the actual previous calendar
period. Label ongoing periods and preserve missing-import coverage. Snapshot stock
counts remain separate. No schema, policy or configuration change.

## 2026-12-01 — Activity calendar reporting installed

DEV/TEST f07d12c and targeted PROD e4dc42d provide calendar period selection.
PROD November figures match the original overview; historical coverage gaps stay
visible. Data/configuration preserved; schemas unchanged. See
[deployment evidence](docs/deployment/ACTIVITY-PERIODS-2026-12-01.md).

## 2026-12-01 — production User Activity history from January

Seven existing backfill jobs fill January–July 2026. Verification and IMT now have
334/334 complete UTC days through November; previous August–November aggregates
are unchanged. Application, schema and cadence unchanged. See
[executed retrieval evidence](docs/deployment/ACTIVITY-BACKFILL-2026-12-01.md).

## 2026-12-01 — compact Operations display (CHG-051)

Collapse Activity reporting controls initially, fix the shared footer with content
clearance, show Locations CH/LIE and Active/Suspended snapshot metrics with explicit
unknown countries, and remove duplicate GTIN presentation from exception context.
Preserve distinct normalised codes and all original data. No schema/policy change.

## 2026-12-01 — Operations display refinements installed

DEV/TEST d634ad9 and targeted PROD Operations e72ab47 now provide compact period
controls, fixed footer, revised Locations metrics and duplicate-code suppression.
Schemas/configuration and annual reporting data unchanged. See
[executed deployment evidence](docs/deployment/UI-POLISH-2026-12-01.md).


## 2026-12-01 — separate monthly OBP references (CHG-052)

- Add administrator-confirmed EMVO CSV Drop-Zone with validation, preview,
  stale-import protection and atomic replacement of current reports.
- Add separate CH uploader, EMVS MAH–OBP and Portal views with source-labelled
  contacts, original downloads and explicit ID-based product/MAH references.
- Preserve CRM contacts, permissions, rule configuration and Hub state.


## 2026-12-01 — OBP and SMVS agreement report (CHG-053)

- Add Reports → OBP & SMVS agreements with current ID/SAI/GLN-based product
  assignments, agreement-status filters and product/CRM/contract links.
- Keep unresolved identity mappings separate from missing signed agreements;
  label current sources and exact monthly CH PMD pair evidence. Read-only.


## 2026-12-02 — filtered alert workload figures (CHG-054)

- Show matching, locally open and locally completed counts for the exact SQL
  filter selection across all pages; retain overall source inventory separately.
- Replace confusing completion wording with Local processing completed while
  preserving all local decisions, notes, rule state and Hub separation.


## 2026-12-03 — generic exception-rule actions (CHG-055)

- Separate local completion and review actions from alert-type conditions.
- First executable rule in ID order wins across batches; review marks and
  decisions are protected. Preserve A7 evidence during audited action assignment.
- Hub closure remains unavailable pending IQE. No schema change or Hub writes.


## 2026-12-04 — Rules workspace and decision evidence (CHG-056)

- Generic overview/editor, Save changes, optional change note and contextual preview.
- Audited editable execution order; existing policies keep their current order.
- Readable applied criteria and values per alert; old decisions remain unchanged.
- Internal history retained; Hub closure unavailable; no schema migration.


## 2026-12-04 — rule editor cache correction (CHG-057)

- Request content-matched browser code after UI updates.
- Restore Conditions editing and guard submission if editor loading fails.
- Existing rules, notes, ordering and decision evidence remain unchanged.


## 2026-12-04 — Remove automatic-rule Pack Audit requirement (CHG-058)

- Remove the additional Pack Audit switch and automatic report eligibility check.
- Preserve configured Exception/PLU conditions, precedence and work protection.
- Keep individual Pack Audit investigation and immutable historical evidence.
- Retire old stored flags compatibly; new saves omit the obsolete field.


## 2026-12-04 — Bounded fast rule catch-up (CHG-059)

- Prefilter safe local-completion candidates in SQL; retain full evidence checks.
- Prioritise recent observations and drain multiple short transactional batches.
- Bound work by time/batch budgets, respect shutdown and avoid rule starvation.
- Preserve rule criteria, priority, protected work and audit; no schema migration.
