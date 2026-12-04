# SMVS Operations change register

Use one entry per change or independently reviewable increment. Record
scope, requirement and risk references, and the evidence and decision for
the release. The pre-release baseline for comparison is `d446f5d`.

Current phase: **owner-operated pilot evaluation**, confirmed 2026-11-25.
Development and installed scope are distinguished in the
[pilot checkpoint](../deployment/PILOT-2026-11-25.md) and [changelog](../../Changelog.md).
Neither the pilot source checkpoint nor the requirements drafts are an approved
QMS baseline. Subsequent server changes follow development, verification and a
committed, identified source candidate.

| ID | Proposed on | Change | Release target | Status |
| --- | --- | --- | --- | --- |
| CHG-001 | 2026-11-17 | Display AMS Hub information in Exceptions | Pilot server | Read-only view deployed; UAT/PRD retrieval and application checks recorded. Formal validation acceptance remains pending. |
| CHG-002 | 2026-11-17 | Reconcile confirmed Hub closure into local Case closure | Confirm after CHG-001 | Recorded. Implementation and acceptance pending. |
| CHG-003 | 2026-11-17 | Complete transaction audit and protected retention/recovery | Current pre-release assessment | Requirements recorded. Coverage review and backup design pending. |
| CHG-004 | 2026-11-17 | Background Hub change synchronisation | To discuss | Proposed. Cadence and reopening response pending. |
| CHG-005 | 2026-11-18 | Expose retained Catalogue Snapshot fields in personal views | Next increment | Implemented locally; server unchanged. |
| CHG-006 | 2026-11-18 | Download current table views as audited CSV | Next increment | Implemented locally; acceptance and deployment pending. |
| CHG-007 | 2026-11-18 | Typed Excel view downloads preserve identifiers | Next increment | Implemented locally; acceptance and deployment pending. |
| CHG-008 | 2026-11-25 | Reduce import worker memory pressure | Pilot server repair | Implemented and verified on development and server; reconciled in `f951354`. |
| CHG-009 | 2026-11-25 | Expandable import failure diagnostics | Pilot server repair | Implemented and verified on development and server; reconciled in `f951354`. |
| CHG-010 | 2026-11-25 | Pilot consolidation and development-first workflow | Development checkpoint | Phase decision recorded; source, delivery scope and draft evidence consolidated. No additional feature deployment. |
| CHG-011 | 2026-11-25 | Local CRM relation lookups and integrity checks | Local experiment | Implemented and verified locally; owner review and FRS/RA/RTM update pending. |

## CHG-021 — Hosted Alert Desk TEST pilot and validation preparation

The initial preparation below is historical; the installed-state subsection
records the subsequent owner decisions, rollout and actual verification.

- **Request/date:** 2026-11-26. Owner authorises transfer to a synthetic TEST
  installation, requests validation instructions and comparison of VPN versus
  public TEST Connect access. This does not authorise production rollout.
- **Preparation:** [Deployment/access plan](../deployment/ALERT-DESK-TEST-PREPARATION.md)
  identifies localhost-only origins, development gates, capturing SMTP and missing
  public gateway packaging. Do not bypass these by exposing a development runtime.
- **Validation:** [20-case execution guide](ALERT-DESK-TEST-VALIDATION.md) with
  installation/data prerequisites, roles, expected outcomes, timing-policy gate,
  evidence/deviation record and acceptance decision. All TEST cases unexecuted.
  FRS-EXC-011 specifies existing URS-122 behaviour; FRS-EXC-012 specifies planned
  hosted controls. RA/RTM addenda retain open controls and residual acceptance.
- **Target:** Owner supplied `env-1900268.jcloud.ik-server.com`. Read-only HTTPS
  inspection identifies VerifyIt and `x-verifyit-environment: test`; separate
  VerifyIt deployment records identify that application's validation environment.
  Clarify Operations coexistence/target before mutations. No service/data changed.
- **Access proposal:** Operations staff remain on VPN; external participants use
  a dedicated HTTPS TEST Connect hostname with scoped invitation/mailbox access.
  VPN-only is an alternative for initial internal testing. Public-mode choice and
  approved test mail recipients remain pending.
- **State:** Documentation/preflight only. Candidate local participant functions
  at `f9245ba`, schema 0055; hosted portability and actual deployment pending.
  Existing PROD Operations/Connect and local services remain unchanged.

### CHG-021 hosted implementation — authorised shared TEST target

The owner confirmed coexistence with VerifyIt in env-1900268 and selected a
separate public TEST Connect access. Read-only preflight verifies an existing
dedicated `smvsops_test` account, empty Operations schema on TEST node221861 and
the separate VerifyIt schema. No production credentials or data are reused.

The local candidate adds validated origins, explicit TEST-only enablement with
production refusal, same-node loopback API, configured invitation/update/reminder
links, HTTPS cookies, Host/Origin and peer checks, an aggregate command ceiling,
and a synthetic-data banner. A private capturing SMTP service has no external
delivery path. Separate TEST service launcher filters DB/source keys out of the
gateway/capture environments. Existing synthetic seed is reused only on the
verified empty TEST store; pre-authenticated fixture sessions are invalidated.

Deployment uses a new provider hostname/vhost and dedicated runtime/processes;
VerifyIt's canonical hostname/vhost remains unchanged. Initial staff access is an
authenticated SSH tunnel, not a public Operations route. Future VPN-only HTTPS
staff access and approved external mail remain separate configuration work.
See `deploy/alert-desk-test/README.md` for the installed design. Actual rollout
and TEST verification evidence must be appended after execution.

### CHG-021 installed TEST evidence — 2026-11-26

Installed source `42f85d6`, schema 0055, 632 source/support hashes verified.
[Deployment record](../deployment/ALERT-DESK-TEST-2026-11-26.md) links actual
HTTPS End User/MAH mailbox verification, comments/templates, scope/private-path
refusals and staff rendering. Six synthetic alerts; no external delivery.
Four dedicated supervised services and private staff tunnel are running. VerifyIt
data (17 tables, 204 existing rows), vhost and release remain unchanged; PROD is
unchanged. Test participant/staff check sessions were revoked after execution.

586 local tests pass. Hosted final regression: 582 pass, four SQLite downgrade
cases deselected after documented 3.34.1 platform failures; these are not counted
as passed or restored. First setup/interpreter/archive/seed issues and corrective
commits are recorded in the deployment evidence. Actual MySQL upgrade succeeded.
Formal 20-case execution, staff enrolment, timing decision, approved external
test mail, recovery rehearsal and wider audit/retention acceptance remain open.

## CHG-001 — AMS Hub in Exceptions

- **Purpose.** Give NMVO staff the shared Hub status and investigation history
  alongside the existing exception and RCA evidence.
- **Scope.** Match the local Exception and Hub Alert by the exact
  `uniqueAlertId`. Show the Hub Alert status, attributed investigation states
  and history in the Exception detail and RCA. Identify the source and distinguish
  unavailable Hub data from an accessible Alert with no history. Exceptions
  API remains the source for local Alert and transaction details. Open the
  Exception detail from the existing list to see the Hub information.
- **Layout refinement.** In Exception detail, place the AMS Hub panel directly
  below Request & participants in the right column. The technical source
  observations follow Pack & product in the left column. The compact panel shows
  overall status and the latest recorded status change with actor and UTC time.
  A dedicated **AMS Hub** record tab, after Root cause analysis, loads the
  investigation on demand and presents newest-first event cards with complete
  reason/message text. No table view, search or column-configuration controls
  are required for this short history. Preserve the list scope in record/tab links.
  Local RCA and Hub status remain distinct. This refinement does not introduce
  list-driven Hub polling or AI decisions.
- **Transient failure handling.** Allow up to 12 seconds of response inactivity
  per HTTP request, with a four-second connection timeout. Distinguish a timeout,
  authentication, configuration or Alert identity failure in safe user-facing
  feedback and provide Retry/Refresh links. A repeated direct PROD check returned
  the Alert and history successfully. The portal regression covers a timeout and retry link.
- **Data and access.** Use the configured Hub environment and the internal
  Operations access boundary. Keep credentials, raw authentication responses
  and access tokens out of application output and logs. This change reads the
  Hub. Local Case state stays under the existing workflow until CHG-002.
- **Impact.** [URS-109](../requirements/URS-001%20User%20Requirements%20Specification.md#urs-109),
  [FRS-EXC-009](../requirements/FRS-EXCEPTIONS-001.md#frs-exc-009),
  [RA-01, RA-02, RA-14](RA-001.md),
  [RTM-001](RTM-001.md). Check the release's qualification scope with EMVO
  before enabling the Operations connection in production.
- **Evidence and acceptance.** Direct UAT checks verified Alert and history
  retrieval and an End User investigation update. A separate direct PROD
  check on 2026-11-17 verified authentication, Alert listing and one matching
  investigation history. For the application increment, demonstrate exact-ID
  matching, separate local and Hub statuses, an Alert with history, an empty
  history, a missing Alert, API unavailability and restricted access. Verify
  that existing Exceptions navigation and local RCA remain usable in each case.
  Use UAT to verify an inbound OBP Finding. The release record will link the
  tested build and results.
- **Operation.** Set `AMS_HUB_ENVIRONMENT=uat` for qualification or
  `AMS_HUB_ENVIRONMENT=prd` for the approved production connection. Use the
  five matching `AMS_UAT_*` or `AMS_PRD_*` values. The feature is off by
  default. Signed-in investigation staff use **Load AMS Hub investigation**
  in Exception detail or RCA. The synthetic workspace excludes the connection.
- **Implementation evidence.** The portal regression test covers the on-demand
  read, matching IDs, remote closure alongside an open local Case, unauthorised
  access, empty or unavailable history and upstream failure. A direct read
  through the new adapter returned the expected UAT Alert and its two history
  events. The inbound OBP exercise and business acceptance remain open.

## CHG-002 — Automatic local closure

- **Scope.** Make automatic local closure configurable by an Administrator.
  Audit the persisted setting and changes. When enabled, close the local Case
  when the Hub confirms `Closed` for every
  linked Alert. Record the Hub origin and affected Alert IDs in the Operations
  audit trail. Write the change to the local Case only. See the
  [agreed closure rule](../architecture/NAMS-Architecture-Proposal.md#automatic-local-closure-from-ams-hub).
- **Impact.** [URS-109](../requirements/URS-001%20User%20Requirements%20Specification.md#urs-109),
  [FRS-EXC-009](../requirements/FRS-EXCEPTIONS-001.md#frs-exc-009),
  [RA-04, RA-11](RA-001.md), [RTM-001](RTM-001.md).
- **Acceptance.** Verify enabled/disabled behaviour, persistence, permissions
  and audit of the configuration. Demonstrate single and multiple Alert Cases, partial or
  missing Hub status, a Finding without closure, repeated synchronisation and
  the audit record. Specify the handling of any later Hub reopening separately.
- **PRD review example, 2026-11-17.** The reviewer observed an Intermarket
  Alert with current Hub status `Closed` and a closure action attributed to an
  End User in DE, with a timestamp and reason. The role-specific investigation
  indicators were blank. Use an equivalent synthetic case to verify that
  Operations closes its local Case or completes its local support work once
  current Hub closure is confirmed for every linked Alert. Preserve the foreign
  actor attribution and reason when supplied. If the current status cannot be
  retrieved, keep the local Case open until closure can be confirmed.

## CHG-003 — Transaction audit and protected retention

- **Scope.** Audit every user and system transaction, including reads, exports,
  interface requests, failed attempts and automatic decisions. Apply
  FRS-CORE-007 and the [retention and recovery concept](AUDIT-BACKUP-CONCEPT.md).
- **Impact.** URS-003, URS-096, URS-110, FRS-CORE-006/007, RA-07 and RA-12.
- **Acceptance.** Review coverage by workflow, verify atomic changes and audit,
  protected archive, retrievability and reconstruction after isolated restore.
  Confirm category-specific retention, backup schedule, RPO/RTO and owners.

## CHG-004 — Hub synchronisation proposal

- **Proposal for discussion.** Load new matching Alerts initially with bounded
  concurrency and reuse local Hub observations in the UI. Poll
  `GET /api/v1/investigations/details` by action time in the background,
  including updates to locally closed Cases. Refresh current Alert status for
  affected IDs where required. Persist a checkpoint with overlap and duplicate
  detection. Indicate freshness and incomplete or failed retrieval.
- **Traffic.** Separate Hub work from rendering the Exceptions list. Repeated
  list loads use local observations. Query volume follows change pages and
  affected Alerts, rather than the number of list renders. Cadence and
  individual-view refresh policy remain for discussion.
- **Reopening evidence.** EMVO-00470 v4.0 pp. 43–44 allows transitions out of
  Closed for authorised actors. Section 7.6 pp. 54–56 describes archived Alerts
  as read-only through the Hub APIs. A local Closed Case therefore remains
  eligible for change monitoring. Agree whether a detected reopening reopens
  the local Case automatically or raises a review task.
- **Impact and acceptance.** URS-109, FRS-EXC-010, RA-11 and RA-14. Verify
  pagination, bounded time windows, retries, duplicate events, interruption,
  catch-up after downtime, Hub archival and a burst of 1,000 Exceptions.

A71 correlation remains a follow-up to verify against Hub data and evidence of
the relevant distribution market.


## CHG-005 — Catalogue Snapshot fields in personal views

- **Problem.** Products retained total/active Pack counts and OBP information,
  but the view picker and SQL field registry exposed only five business columns.
- **Scope.** Explicit shared rendering/SQL catalogue for retained operational
  Snapshot fields. Products adds numeric total/active Packs, state, OBP name/ID,
  EMVS MAH ID, source code/scheme, original creation/withdrawal values, withdrawal
  reason and national/Article 57 codes. Batches and related Batches add the
  Product's OBP and retained manufacturer/market/creation/multimarket/recall fields.
  Additional columns are optional; existing layouts and field keys are preserved.
  Direct product/batch search also matches OBP name/ID.
- **Interpretation.** SAI remains authoritative for Swiss Product and MAH names.
  Source dates stay labelled as supplied values, without inferred date/time-zone
  conversion. Missing numeric values stay missing; zero is a real value.
  Packs > 0 and Active packs > 0 are different conditions and neither establishes
  an upload during a particular period. Use Upload History for dated events.
- **Impact.** FRS-CORE-002; RA-02 and RA-03. No import, mapping, schema or data
  migration. Reads use existing retained Snapshot evidence and typed count columns.
- **Evidence.** Regression tests cover saved MAH + Packs + OBP conditions,
  filtering before pagination, zero versus missing/active counts, leading-zero
  OBP IDs, source-value escaping, unchanged SAI naming, optional defaults, empty
  results and stable Batch/related-Batch field offsets. Reserved action columns
  remain unavailable for SQL conditions or sorting. Formal release acceptance
  remains separate from these local automated checks.


## CHG-006 — CSV for table views

- **Scope.** Shared Actions → Download CSV for CRM, directories, scoped reports
  and other read-only tables. Preserve displayed column selection/order and
  applied query/sort criteria. Paginated views include all matching pages;
  unsaved column changes are honoured without exporting unapplied conditions.
  Existing selected-row actions retain their own scope and confirmations.
- **Implementation.** Retrieve authorised pages sequentially in bounded chunks
  (500 for supported directory paginators). Reuse the report evaluator for both
  displayed results and CSV selection/sort. Detect changed counts, schemas and
  source strips; abort errors/cancellation without a partial download. This does
  not provide a cross-request database snapshot for concurrent CRM modifications.
- **Data.** Quote UTF-8 CSV fields, preserve source text/identifiers and displayed
  numeric formatting, and omit selection/action controls. Prefix formula-like
  values with an apostrophe for literal spreadsheet import. Limits: 50 MiB
  request, 100 MiB generated text and 400,000 rows; reject instead of truncating.
- **Audit and migration.** `0052_portal_csv_exports` adds generation receipts
  containing actor/UTC/source/column metadata, view hash, counts and SHA-256, not
  cell contents. Commit the receipt before releasing bytes. Independent safe
  failure logs cover route validation/generation/storage failures. Receipts prove
  generation, not browser delivery; end-to-end failed-read auditing and protected
  retention/recovery remain CHG-003. Downgrade refuses to discard retained receipts.
- **Traceability.** FRS-CORE-001, FRS-CORE-002, FRS-CORE-007; RA-01, RA-02,
  RA-07, RA-09. Existing access rules govern every retrieved page and CSV POST.
- **Evidence.** Backend CSV/receipt/permissions/origin/error/migration regression,
  Node report-evaluator checks, and headless-browser tests of multi-page Products
  and CRM, hidden/reordered unsaved columns, leading-zero identifiers, multiple
  independent tables, missing-page failure and cancellation. Wide/narrow layouts
  reviewed. Production remains unchanged; only local MySQL is upgraded to 0052.


## CHG-007 — Excel downloads preserve identifiers

- **Problem.** CSV retains the source GTIN digits, but Excel can infer a numeric
  type and remove leading zeros or round longer identifiers. CSV quoting does
  not specify a spreadsheet column type.
- **Scope.** Add Download Excel beside Download CSV using the same current-view
  collector, pagination, cancellation and access/origin controls. Export `.xlsx`
  text cells for identifier/text columns and literal source messages; preserve
  numeric Pack counts as numbers where faithful. Do not coerce date-like batches
  or use spreadsheet formulas to disguise identifiers as text.
- **Integrity.** Known identifier labels/keys override numeric metadata. Leading-
  zero numerics and values exceeding Excel's 15-digit precision stay text.
  Reject unsupported control characters or cells longer than 32,767 characters
  before file generation rather than silently truncating. Spreadsheet work runs
  outside the request event loop.
- **Audit/migration.** `0053_table_export_format` records csv/xlsx in the existing
  generation-receipt store. Old receipts are labelled csv without changing their
  checksums/contents. Downgrade refuses to discard retained Excel provenance.
- **Traceability.** FRS-CORE-002/007; RA-03 and RA-07. Regression covers GTIN/GLN-
  style identifiers, 20-digit serials, date-like batches, numeric Pack counts,
  literal formula text, text fallback for precision risks, failure without
  truncation, format receipts and preservation of pre-existing CSV receipts.
  Production is unchanged; local MySQL is upgraded to 0053.

## CHG-008 — Reduce import worker memory pressure

- **Trigger (2026-11-25).** Production SAI and Daily Snapshot executions repeatedly
  ended with `worker_interrupted`. Supervisor recorded unexpected SIGKILL exits,
  occasionally affecting the portal too. The node has 512 MiB RAM and nearly
  exhausted swap. Local replay of the retained SAI archive peaked at 565.4 MiB.
- **Scope.** Parse SAI XML incrementally and release processed XML elements;
  share repeated field-name strings. Stage Snapshot rows using bounded bulk
  inserts. Read publication source datasets in repeatable, ordered 500-row pages
  and write packages/batches in bounded groups within the original transaction.
- **Integrity.** Preserve source bytes, source values, row order, record hashes,
  stable identities, completeness/duplicate checks, publication selection,
  idempotency and atomic rollback. No database migration, automatic SAI reference
  change, or Alert Desk Pilot activation.
- **Verification.** Retained SAI replay: 94,457 extracted rows, identical complete
  output digest before/after, peak process memory reduced to 182.6 MiB on the
  local measurement host. Regression covers multiple read/write pages, repeated
  iteration, idempotency, completeness rejection and rollback after late writes.
- **Traceability.** Existing import/publication requirements and associated data
  integrity risks apply; this corrects resource usage rather than adding a new
  user capability. Detailed deployment and operational evidence is retained in
  `docs/validation/evidence/2026-11-25-import-memory.md`.
- **Production result.** SAI execution 352 and Snapshot execution 353 succeeded
  on their first manual attempts. Product/batch and participant publications are
  dated 2026-11-25. Worker PID remained stable; portal health remained successful.

## CHG-009 — Expandable import failure diagnostics

- **Scope.** Add a native, closed-by-default **Failure details** disclosure to
  failed/interrupted Run history entries. Show execution ID, error code, elapsed
  time (interruption detection time where applicable), safe explanations and
  suggested checks, plus available source/processing identifiers, statuses and
  failure stages. Source success is explicitly distinct from end-to-end success.
- **Evidence boundaries.** Only read retained records. An explicit source-job
  link takes precedence. A single same-report job within the execution window
  is labelled contextual activity rather than confirmed ownership; multiple
  candidates are not assigned. Hard terminations remain of unknown cause unless
  evidence was recorded. Do not invent OOM diagnoses for old executions.
- **Security and resources.** Existing Imports administrator access remains.
  No new endpoint, mutation or migration. Bounded queries inspect at most two
  candidate jobs and three processing runs per failed entry, without loading
  artifact blobs, URLs, response bodies, exception traces or source metadata.
  Explanations/stage labels are allowlisted; rendered values remain escaped.
- **Verification.** 515 full-suite tests passed. New regressions cover explicit,
  contextual, ambiguous and missing source evidence, source filtering, no Blob
  fetches/secret disclosure, and absence of failure controls on successful runs.
  Browser checks covered 1500/650 CSS-pixel widths and native keyboard expansion
  behaviour. Narrow tables retain the existing horizontal scrolling pattern.
- **Production.** Applied only the Imports query/helper, two templates and scoped
  stylesheet. Backup/manifest:
  `backups/import-failure-details-20261125T074135Z` under the private runtime root.
  Restarted only the HTTPS portal; scheduler PID 117895 remained running.
  Read-only production rendering found 29 SAI and 27 Snapshot detail disclosures
  in their respective latest-30 histories (411/145 ms measured render times).
  Portal health and stylesheet returned HTTP 200; unauthenticated Imports still
  redirected to sign-in (303). Historical failure records were not modified.


## CHG-011 — Local CRM relation lookups and integrity checks

- **Authority/scope.** Owner approved a reversible local trial, following the UI
  proposal and the MAH/year uniqueness clarification. Branch:
  `experiment/crm-lookups-integrity`, based on development checkpoint `4f93b93`.
  No server update, participant delivery or automatic data repair is authorised.
- **Requirements.** URS-001 draft v0.11, URS-111–113. The detailed FRS, risk and
  RTM reconciliation is explicitly deferred until trial feedback and tracked in
  the implementation list. The trial is not a formal validated release.
- **Lookup.** One per-view MAH → Self-declarations selection (highest data year
  or specified year) supplies typed columns, conditions, sorting, links and
  CSV/Excel view exports. It survives preview, private view saving, navigation
  and export paging. No exact turnover value is inferred from the RX sales group
  or from the sales-related fee. Missing data and zero remain distinct.
- **Uniqueness.** Existing duplicates yield a data error and no lookup source
  values. Historical data remains untouched. The current import service locks
  MAHs and rejects a conflicting assigned pair before adding any business rows,
  while retaining staged evidence. No schema migration is applied; a database
  unique constraint and future write/assignment paths remain follow-up work
  after explicit duplicate resolution.
- **Checks.** Read-only CRM Data integrity page with check/severity/type/year
  filters, source links and UTC check time. Required roles apply to non-archived
  MAHs and exclude archived/provisional contacts. A single contact can fulfil
  both roles. Missing SD review uses the existing current invitation scope;
  imported-only links remain review items rather than assumed orphan records.
- **Reversibility.** No new table or source-data transformation. Save trial views
  separately; preserve a private pre-trial MAH-view/preferences backup. Before
  switching back to the base branch, remove the trial views or restore their
  prior configuration: Git alone does not revert database view preferences.

- **Verification.** Clean indexed source export: 521 Python tests and three Node
  tests passed; application import (67 tables), changed Python lint, JavaScript
  syntax and Git whitespace checks passed. New cases cover zero/missing/conflict
  selection, fixed/highest year, private view ownership/validation, required lookup
  context, sorting/filtering before pagination and export-page collection, read-
  only integrity checks, dual contact roles, malformed/unavailable assignments,
  imported-only relations and atomic duplicate-import rejection with staged data
  retained. A synthetic browser fixture verified saving a fixed-year view and a
  48-MAH CSV across two pages, plus integrity navigation at 1500/650 CSS pixels.
  Existing dependency warnings are unchanged. No operational records were repaired.


## CHG-012 — Structured declaration lookup and related-record return navigation

- **Authority/scope.** Owner requested local implementation of the structured editor
  and explicit return link to the originating record. Continues CHG-011 on
  `experiment/crm-lookups-integrity`. No production deployment or data repair.
- **Requirements.** URS draft v0.12, refined URS-111 and new URS-114. FRS, risk and
  RTM reconciliation remain tracked for trial acceptance; no approved QMS baseline.
- **Lookup.** Separate Lookups tab; up to eight typed conditions combined as AND/OR,
  Unique match or Min/Max numeric record selection, and explicit output projection.
  Only configured lookup outputs are offered as columns. Source year/selection
  context stays mandatory when showing values. Sort/filter output dependencies
  block removal until resolved. No arbitrary selection on ties; no aggregation.
  A candidate's duplicate MAH/year cannot be masked by filtering its other source.
  Empty numeric fields are excluded from Min/Max; zero remains a valid value.
  Legacy highest/fixed-year saved views remain readable without a migration.
  This increment has one Self-declarations definition per MAH view. Independent
  named lookups and Contracts remain separate follow-up work.
- **Navigation.** Explicit source kind/ID with allowlisted view context and section,
  independent of browser history and shared session state. Source names are resolved
  from the database, not query text. Contacts retain origin during edit/save/cancel;
  related-parent contact Previous/Next is scoped to assigned contacts. MAH agreement
  and selected-declaration links carry the same return context. Directory back links
  remain separate. Invalid/missing sources omit the extra link. No external return
  destinations, nested origin chain or source edit commands are accepted.
- **Reversibility.** No schema/source-data change. Save new trial views separately;
  new structured view configurations are not understood by the previous revision.
  Remove those trial views or restore their pre-trial configuration before rolling
  source back. Existing prior views are converted only on user apply/save.
- **Verification.** Regression tests cover AND/OR, Unique/Min/Max, ties, empty/zero,
  hidden duplicate sources, output dependencies, saved views and malformed input;
  source identity, view/section preservation, scoped contact navigation, editing,
  saving and invalid/missing origins. Browser and final suite evidence recorded below.

- **Final evidence.** 523 full-suite Python tests and three Node export tests
  passed; changed Python lint, module syntax and Git whitespace checks passed.
  Isolated browser review at 1500/650 CSS pixels verified the new Lookup/Columns
  panels, typed conditions, projection, save/reload and an exact 48-record CSV
  across two pages. Contact review verified source identity/view/section,
  parent-scoped Previous/Next and edit/cancel preservation. Save preservation is
  covered by the HTTP regression. Fixture checks made no operational data edits.


## CHG-013 — One display selector for lookup fields

- **Authority.** Owner feedback identified duplicate column selection and unwanted
  compulsory context columns in CHG-012. Local development correction only.
- **Behaviour.** Lookups → Columns to display is the sole control for related
  display fields. Checked fields appear immediately and persist through apply,
  private view saving/reload and complete-view exports. Columns contains fixed
  directory fields only; fixed-field ordering/reset does not alter lookup choices.
  SD year and Selection result are optional. Duplicate/ambiguous selections are
  labelled in affected cells, so omitting the diagnostic column cannot disguise
  an invalid source choice. Original source evidence is unchanged.
- **Compatibility.** Existing configured outputs remain selected and may be
  unchecked. No silent database rewrite, schema migration or server deployment.
  Stale layout settings cannot suppress checked outputs or add unchecked ones.
- **Requirements.** URS-111 refined in draft v0.13; deferred FRS/RA/RTM reconciliation
  remains tracked. This is not an approved validation baseline.

- **Verification.** 524 full-suite Python tests, three Node export tests and changed
  Python/JavaScript/whitespace checks passed. An isolated synthetic browser fixture
  verified that selecting only RX packs sold immediately adds only that related
  column, optional diagnostic toggles, fixed-only Columns/reset, apply/save/reload,
  duplicate error labels without a diagnostic column, and an exact 48-row CSV over
  two pages at 1500/650 CSS-pixel widths. No operational views or records were edited.


## CHG-014 — Independent Agreements lookup

- **Authority/scope.** Owner requested the same lookup behaviour for Agreements.
  Continues the local `experiment/crm-lookups-integrity` trial; no server deployment,
  migration, external delivery or automatic record changes.
- **Behaviour.** Lookups → Relation switches between two independently retained
  configurations: Self-declarations and Agreements. Each uses typed AND/OR conditions,
  Unique match or Min/Max, and directly selected optional display fields. Columns
  contains fixed MAH fields only. Conditions/sort dependencies remain validated.
- **Agreement semantics.** Use explicit MAH/agreement assignments, including a
  contract shared by several MAHs. Several linked agreements are allowed, rather
  than treated as duplicate declaration-year data. Min/Max uses signing date;
  missing dates are excluded and ties never select by ID/source order. Outputs
  come from a single matching contract. Status and signing date do not establish
  legal validity. Imported start/termination date text remains unchanged and is
  not used as a guessed chronological discriminator.
- **Integration.** Typed main-view filtering/sorting occurs before pagination.
  Both configurations survive saved private views, inline URLs, record navigation
  and frozen multi-page export scope. The Contract ID opens the selected agreement
  with an explicit return to its source MAH/view. A selected agreement summary is
  available in that MAH detail. Shared typed rule evaluation retains the declaration
  lookup's independent MAH/year duplicate protection and legacy saved views.
- **Requirements/rollback.** URS-111 updated in draft v0.14; FRS/RA/RTM reconciliation
  remains deferred and tracked. New trial views require removal/restoration before
  reverting to a revision without agreement fields. No approved QMS baseline implied.
- **Verification.** 526 full-suite Python tests and three Node export tests passed;
  changed Python lint, JavaScript syntax and Git whitespace checks passed. Regression
  coverage includes shared/unlinked contracts, typed dates, missing dates, min/max,
  ties, independent SD/agreement settings, private view ownership/dependencies,
  pre-pagination date filtering/sorting, original start/termination text and exact
  source-MAH return. Isolated browser review at 1500/650 CSS pixels verified relation
  switching without configuration loss, typed date controls, latest Signed selection,
  optional outputs/fixed-only Columns, saved-view restoration, a 48-row two-page CSV,
  and agreement/source-MAH navigation. No operational records/views were edited.


## CHG-015 — CRM cutover, unified affiliations and recovery

- **Authority/scope.** Owner approved the analysed cleanup and relationship work,
  including productive follow-through, to start maintaining CRM data in Operations.
  Obsolete source deletion remains deferred. Preserve authentication, production
  boundaries and the development-only Alert Desk Pilot gate.
- **Relations.** Schema 0054 adds stable IT supplier identities, general Contact
  affiliation rows with typed FK targets/one-target constraints/unique pairs and
  minimal link audit events. Existing guarded organisational role profiles remain
  the single authority for SPOC/Alert recipients; the unified read service projects
  those roles together with general membership. Import membership grants no roles.
  General editing cannot remove an active organisational role. Manual deactivations
  are retained as reimport tombstones. Erasure detaches links consistently.
- **Migration.** Read-only preview and explicit apply resolve only exact/unique
  source references in both directions; unresolved references remain integrity
  review items. Supplier target IDs survive new staging rows for the same key.
  Repeated apply is idempotent. Local rehearsal: 306 general links, 15 unresolved
  references, zero additions on repeat; original MAH/Contact/End User/Agreement
  row counts and full-row fingerprints remained unchanged on local application.
- **Fields/views.** Remove agreed obsolete source fields and normal import suffixes;
  retain original evidence/internal timestamps. Shared logo display replaces raw
  logo columns without claiming a new image archive. Display-only old view keys
  are cleaned/mapped; retired predicates/sorts fail closed with repair guidance.
- **Reimport.** Existing CRM values are retained. End Users are matched by exact,
  unique source identity across successive staging rows; missing/changed/ambiguous
  identities require review. Existing import/role/erasure protections remain.
- **Recovery.** Private streamed consistent full-database backup includes document
  blobs and audit, checksums/manifest, credential-safe invocation and run locking.
  No automatic retention deletion. Standalone private-config mode supports a
  database-node job without application dependencies. Initial local SQL backup
  restored in a network-isolated MySQL instance, including 111 MAHs, 306 Contacts,
  56 End Users, 99 Agreements and 192 artifact blobs (359,834,863 source bytes).
  Online schema upgrade and affiliation migration were rehearsed on that restore;
  offline migration safeguards were preserved. A second backup preceded local
  schema/data migration. Private evidence: tmp/crm-cut-review and tmp/crm-cut-backups.
- **Requirements.** URS draft v0.15, URS-115–117; FRS/RA/RTM and formal QMS release
  approval remain outstanding. No five-year backup retention/off-site coverage or
  ongoing backup monitoring is inferred from these initial controls.
- **Verification.** Clean staged-source archive: 535 Python tests passed (one
  existing dependency deprecation warning). Three Node export tests passed;
  desktop/narrow browser review covers organisation editing, saved-view repair,
  six cleaned field catalogues and navigation. Changed-source lint, JavaScript
  syntax and Git whitespace checks passed. Production close-out is recorded
  separately after application of the committed candidate.
- **Production close-out.** Runtime `8e9748d`, schema 0054; 393 committed files
  verified. Existing CRM rows/counts unchanged (111 MAHs, 309 Contacts, 59 End
  Users, 99 Agreements). Added 306 affiliations; repeat zero; 15 unresolved
  references await owner review. Production full backup restored and online
  migration rehearsed, including stored documents. Daily 01:30 UTC backup on the
  database node uses a dedicated read account and preserves existing cron jobs.
  Temporary DDL account removed, runtime privileges/authentication unchanged,
  Alert Desk Pilot disabled. CRM/default-view/form rendering and HTTPS probes
  passed. Full scope, recovery boundaries and evidence:
  docs/deployment/CRM-CUTOVER-2026-11-25.md. No obsolete evidence deleted.


## CHG-016 — API Access snapshot investigation (local pilot)

- **Request.** Investigate WAF User-Agent/IP observations against NMVS client
  access context. Historical SDS already identified five snapshot API Usage /
  Security Monitoring datasets; staging retained them but no combined UI existed.
- **Scope.** User → API Access reads successful, retained Daily Snapshot staging
  directly: Verification, Authentication, Identity, Reporting, NMVO Exception.
  No schema migration, new source call, raw-data rewrite or import replay. A
  successful latest delivery is pinned explicitly in the URL and all subsequent
  pages/exports. Historical selection is read-only; source-qualified provenance
  and absent-versus-empty section coverage remain visible.
- **Investigation.** Combined User-Agent/IP search, service and supplied last
  request dates, server-side saved view conditions/sorting before counts/paging,
  optional version columns, original-row evidence, same-view CSV/Excel. Metrics
  use the same filters and count observations/distinct source IDs only. Participant
  record links require the exact published snapshot, namespace and source IDs.
- **Boundary.** Existing authenticated NMVO staff access; no public endpoint or
  inferred role. No WAF timeout/volume, URL path/operation, destination-market or
  IP-geolocation claims; generic library User-Agents are not unique client IDs.
  URS draft v0.16 / URS-118; FRS/RA/RTM reconciliation and owner acceptance remain
  open. This increment is local until a separate recorded production deployment.
- **Verification.** 541 Python tests passed (one existing dependency warning),
  including API correlation/date scope, failed/missing/empty deliveries,
  source preservation/escaping, exact-snapshot links, authenticated NMVO access
  and saved server conditions/sorting. Browser review at 1500/650 CSS pixels
  confirmed toolbar/optional columns (including enlarged portal text), agent/IP scope, a 46-row CSV across two
  pages and original-evidence return context. Actual local MySQL rendering
  returned 48 observations across all five sections for 2026-11-10. No
  operational records were modified by these checks.


## CHG-017 — Multiple requesting-market selection (local pilot)

- **Request.** Select several markets while investigating Swiss product Alerts
  from abroad; clarify the EU source value. No production deployment implied.
- **Scope.** Multiple checkbox selection in Exceptions, using SQL IN (OR) before
  counts/paging alongside existing conditions. Empty means All. Bounded canonical
  comma-separated scope supports old scalar links/views and repeated native GET
  values; unknown selected codes remain explicit. No schema/source-data changes.
- **Integration.** Shared view controls serialize all selected values into one
  saved quick-filter value, preserving scope on Apply/save/restore, pagination,
  detail/return and CSV/Excel exports. Native multiple selection is the fallback.
  Summary/fieldset keyboard controls retain visible selection and Escape behaviour.
- **Source meaning.** EU is labelled Hub/OBP only in the selector; raw source codes
  remain unchanged. API Swagger defines EU for OBP transactions. EMVO-00306 and
  EMVS Master Data Guide distinguish this context from explicit PMD target-market
  distribution; an IMT can query another market without local pack-data copies.
- **Related correction.** Browser testing exposed an existing race: Actions
  relocation discarded the selection-count element inside its summary. Move it
  into the retained Actions body so row selection/count/button states initialise
  regardless of script order. No action endpoint or permission changes.
- **Verification.** Full Python suite: 542 passed (one existing dependency
  deprecation warning). Regression covers OR selection before pagination, scalar
  and repeated GETs, EU inclusion, unknown/oversized/invalid values and detail
  scope. Browser review confirms checkbox selection, Apply/private save/restore,
  47-row two-page CSV, detail return, Clear/All, Escape, preserved row-selection
  counter and 1500/650 CSS-pixel layouts. Lint, JavaScript syntax and Git whitespace
  checks pass. Temporary fixtures contain synthetic records only.
- **Documentation/boundary.** URS draft v0.17 / URS-119, guide and ToDo updated.
  FRS/RA/RTM reconciliation, owner acceptance and production installation remain
  open. Runtime source on production remains the previously recorded release.


## CHG-018 — Imported Exceptions date selection (2026-11-26, local pilot)

- **Request/scope.** Prevent the raw 367-day limit response; provide Last month,
  Last 3 months, Last year and All in Exceptions and Alert Trends.
- **Selection.** Min/max published query periods in the current source namespace
  supply native picker bounds, including zero-alert days. The upper date is capped
  at UTC today. No history disables the editor. Gaps remain gaps in trend coverage.
- **Behaviour.** Calendar shortcuts end at the latest imported date and are clipped
  to the first imported date. Apply/Save store explicit dates; pagination, detail
  navigation and exports retain that scope. Remove the 367-day view/navigation
  limit, without changing external acquisition limits. Old out-of-range URLs/views
  redirect to constrained explicit dates, preserving other conditions; invalid
  editor dates produce an in-page message. All dates retains the current case status.
- **Risk/boundary.** Local read-only scope/UI change; no schema, source-record,
  production configuration or acquisition change. Existing authorisation, response
  tracking/all-date work queues and CSV audit receipts remain in force. A stable
  range is retained per view/export; it is not automatically extended mid-export.
- **Verification.** 544 tests passed, including two-year retained windows with
  zero-alert imports, namespace separation, internal gaps, month-end/leap-year
  shortcuts, clipping and long-period record navigation. Real Chrome checks at
  1500/650 CSS pixels verify toolbox relocation, shortcuts, Apply, native minimum,
  invalid-date feedback and the independent Trends form. Existing multi-market
  saved-view and multi-page export regression checked in the browser.
- **Documentation.** URS draft v0.18 / URS-120, guide and implementation list updated.
  FRS/RA/RTM reconciliation and owner acceptance remain pending before baseline.
  Development only; no production deployment authorised by this change.


### CHG-017/018 deployment acceptance — 2026-11-26

Owner accepted and authorised production installation. Targeted, committed/pushed
runtime `ae866214c23e002140f95877a77ea411a017a420` installed from the CRM baseline;
API Access and Alert Desk Pilot excluded. Schema/configuration unchanged. 538
candidate tests and production scope/health/authentication/source-preservation
checks passed. [Deployment evidence](../deployment/EXCEPTIONS-DATES-2026-11-26.md)
records 398 hashes, rollback archive and actual real-data checks. Earlier local
status statements above describe the state before this authorisation. Formal
FRS/RA/RTM reconciliation and QMS baseline approval remain pending.


## CHG-019 — Pack Audit background-worker feedback (2026-11-26, local)

- **Trigger.** Owner observed an indefinitely Queued Pack Audit request. Diagnosis
  found the request in development, not production: the local worker had no
  heartbeat since 2026-11-21. Restarting manual processing completed the previously
  requested report (7 events / 4 transactions). Production was healthy/unchanged.
- **Scope.** Read-only Pack Audit status before and after request. Display actual
  environment, worker heartbeat UTC, request time and attempt count, with a link
  to Imports status. Reuse one liveness helper for Imports and Pack Audit.
- **Rules.** Worker heartbeat every 15 seconds; accept running/manual workers up
  to 60 seconds old (15-second future clock tolerance). Stopped/missing/stale
  workers do not establish liveness. Recognise recorded imports/report tasks and
  future retry deadlines. With no such explanation, warn after two minutes of
  eligible queue wait, allowing grace after worker startup or retry eligibility.
- **Safety.** A heartbeat establishes recent liveness, not guaranteed queue/source
  progress. Stale running work is unconfirmed, not automatically failed. Queue
  creation remains allowed with a visible offline warning and deduplication;
  no new API request, process start or stored-state mutation during GET/refresh.
  Completed source evidence stays available. No schema/configuration changes.
- **Verification.** Local automated checks cover missing/stopped/stale/manual/
  automatic/future heartbeats, duplicate POST preservation, busy import, delayed
  pickup, worker restart grace, retry and running/unconfirmed transitions. Real
  Chrome at 1500/650 CSS pixels verifies the warning and automatic transition to
  connected/queued after a heartbeat returns. No report is submitted by that check.
- **Result.** 553 tests passed (one existing Starlette/httpx deprecation warning);
  targeted Pack Audit/Imports checks repeated after import/UTC-fixture lint cleanup.
  Changed Python passes Ruff.
- **Boundary.** URS draft v0.19 / URS-121, guide and ToDo updated. Local pilot only;
  FRS/RA/RTM reconciliation and production rollout remain pending. Previously
  authorised CHG-017/018 deployment does not include this increment.


### CHG-019 rollout — 2026-11-26

Owner acceptance and production installation completed. Runtime
`9c04152ec605ffa04d3311ca8dc7fd901e4b71ee` is the targeted successor to `ae86621`,
with unchanged schema 0054. 547 candidate tests and authenticated production
Pack Audit/Imports checks passed; 399 hashes and existing source/CRM/request records
verified. [Evidence](../deployment/PACK-AUDIT-WORKER-2026-11-26.md) retains the
rollback location and actual results. Earlier local-only statements above describe
the preceding stage; Alert Desk Pilot and API Access remain local.


## CHG-020 — Personal Alert Desk comment templates (2026-11-26, requested)

- **Request.** Users can save their own comments as named reusable templates,
  analogous to the NMVS Alerts workflow described by the owner.
- **Proposed interaction.** My templates selector beside Comment; Insert copies
  selected plain text into the editable draft, Save as template asks for a name,
  Manage templates supports rename/edit/delete. Insertion preserves existing text;
  actual submission remains a separate deliberate action.
- **Identity.** Server-owned personal records: internal PortalUser identity or
  verified participant contact + authorised organisation context. Invitations and
  session tokens are not permanent owners. Shared mailbox/contact identities must
  not be presented as independently verified natural persons. Persist across
  sessions/devices; no global organisation sharing or browser-only ownership.
- **Existing limitation.** The current participant UI exposes Comment only for
  Finding = Other issue, despite the payload supporting an optional comment.
  Review making the free-text comment available for all findings as part of this
  increment, without inferring/changing the structured finding or CAPA answer.
- **Preservation.** Insert/edit draft only; no silent replacement/truncation,
  auto-submit, external communication or closure. Enforce destination limits;
  retain submitted text independently of later template edits/deletion. Record
  template mutations and submitted usage according to the audit requirements.
- **Boundary.** Plain text first. No placeholders, global library or AI generation.
  URS draft v0.20 / URS-122 and ToDo recorded. Implementation, schema/auth design,
  FRS/RA/RTM and acceptance checks remain pending; nothing deployed under CHG-020.


### CHG-020 increment A — General comments (2026-11-26, local)

Owner approved adding an optional Comment field for all findings. Removed the
Other-only visibility/disabled rule from the shared End-user/MAH form. Retain
1,000 characters, source-preserving escaped text, existing authorisation, explicit
submission, append-only finding history and all existing CAPA rules. Reload/amend
loads comments for any finding; the confirmation displays the submitted comment
using textContent. Switching findings does not discard or omit the draft. Shared
assets receive a new cache version. No schema or external service changes.

The Findings payload already supported optional comments for all findings; this
increment exposes that existing capability consistently. It does not send a
comment without a finding or implement the template catalogue. Eight new role/
finding round-trip tests cover persistence, confirmation/amendment markup, escaped
source text, empty optional comments and rejection over 1,000 characters. Browser
verification covers switch-without-loss, submission/reload/amend, NMVO projection,
MAH progress comments and 1500/650 CSS-pixel layouts using isolated synthetic data.
Local pilot only; no production Alert Desk deployment. Personal template ownership,
CRUD and insertion remain pending under URS-122 / CHG-020. FRS/RA/RTM reconciliation
remains required before the controlled baseline.


Verification result for CHG-020 A: **561 tests passed**, one existing Starlette/
httpx deprecation warning. Ruff and JavaScript syntax checks passed. Browser checks
used an isolated temporary workspace; existing review cases were not reset or
submitted by verification. The existing local workspace serves the updated form
and cache-versioned assets on reload.


### CHG-020 increment B — Personal template library (2026-11-26, local)

- **Implemented scope.** Verified End-user/MAH organisation access: list, create,
  insert, rename/edit and remove personal comment templates. Stable owner key is
  `(contact_id, role, crm_organisation_id)`, independent of case/session tokens.
  Active access/membership and case visibility are rechecked on every operation.
  Legacy case-only tokens and internal NMVO closing notes do not own this library.
- **UI.** My templates / Insert / Save as template / Manage templates beside
  Comment. Editor fields do not enter the finding payload. Editor saves never
  mutate the draft; insertion at the remembered caret preserves selected text,
  validates combined length and produces an editable draft only. Existing finding
  submission remains explicit. Network requests have a ten-second bound; errors
  release template busy state so manual comment submission remains available.
- **Persistence/schema.** Local schema `0055_comment_templates` adds templates
  and template-event tables. 80-character name, 1,000-character text, 50 active
  records per owner scope. Normalised name hashes enforce owner-scoped uniqueness;
  access-row locking serialises quota checks. Version checks reject stale edits,
  deletion and insertions. Soft removal releases the active name for reuse.
- **Audit.** Mutation/draft-insert events retain actor access ID, case and before/
  after text/version snapshots in the same transaction. Audit-write failure rolls
  back the template change. An insert receipt records copying to a draft, not proof
  of an unchanged eventual submission; actual submitted comments retain their own
  existing finding/event history. System-wide retention/protection is still CHG-003.
- **Verification.** Tests cover cross-case/session reuse; another role/contact in
  the same organisation; revoked, expired, reassigned or changed-contact access;
  source-case visibility; origin/cookie/payload boundaries; normalised name collision;
  quota, stale versions, transactional audit rollback and unchanged sent comments.
  Migration chain/metadata and upgrade/downgrade preserve existing cases. Real Chrome
  checks create/insert/manage/delete, cross-case reuse, caret/selection preservation,
  old findings, oversized insertion and responsive 1500/650 CSS-pixel layouts.
- **Delivery.** Only local MySQL schema and local pilot/test-workspace services were
  updated. Existing synthetic review cases were not reset. No invitations/messages
  sent by activation; no production schema/configuration or Alert Desk deployment.
  URS v0.22, guide/ToDo updated; owner acceptance and FRS/RA/RTM reconciliation pending.


CHG-020 B verification outcome: **570 tests passed**, one existing Starlette/httpx
warning. Ruff and both JavaScript syntax checks pass. Local MySQL upgrade to
`0055_comment_templates` succeeded; both new mapped tables are readable. Browser
checks also simulate typing during an in-flight insertion: a second length check
preserves the draft and rejects overflow after the receipt returns. The audit entry
records the insertion request, not confirmation of the browser’s eventual edit.
Existing local End-user/MAH test-case URLs serve their separate libraries without
resetting source cases. Main portal reloaded the new model metadata; manual report
worker, production runtime/schema and production data were not changed.


### CHG-020 increment C — Compact picker and separate library (2026-11-26, local)

- **Owner approval.** Accepted the interactive proposal: one Templates picker at
  Comment; all create/rename/edit/remove configuration on My templates. Save current
  comment as template opens that editor prefilled; navigation returns to the same
  Alert. The editor is absent from the investigation DOM, not merely collapsed.
- **Routes.** Authenticated library at `/alerts/{id}/templates`, with a personal
  entry from the case list. Existing case-scoped template API/audit is reused;
  generic entry chooses an authorised case context. With no accessible case, show
  an unavailable-context message. Return destinations are internally constructed
  and retain only the existing view/finding/query/before filters. The standalone
  synthetic workspace provides equivalent role/case routes.
- **Draft integrity/privacy.** Only explicit library navigation stores a snapshot
  in tab-local sessionStorage. Key uses private-API HMAC context tied to the verified
  grant/session and case, not a caller-supplied identity. Restoration within 30 min
  preserves comment and supported unsubmitted answers if the current source/latest
  finding/progress/batch revision matches. A changed case restores only the comment,
  shows a review message and uses current structured answers. Source basis/publication
  are never taken from storage; submission gets a fresh UUID. Completed submissions
  clear the saved snapshot. Storage failure blocks navigation from an editing form
  with an actionable message instead of silently losing work. No drafts enter URLs.
- **UI boundaries.** Picker loads only on opening; keyboard Escape closes it and
  restores trigger focus. Configuration is on the separate page, with dirty-editor
  protection, existing versions/conflict rejection and unchanged ownership/audit.
  Controls stay unavailable until their controller/data is ready. Template storage
  remains server-side; tab-local drafts are not cross-device draft synchronisation.
- **Verification.** Server tests cover separate page, absent inline editor,
  current/foreign access, internally scoped return and query preservation, distinct
  owner draft keys, and read-only rendering. Real Chrome checks full create-from-
  comment/return flow, draft Finding/CAPA, insertion, cross-page edit, preservation
  of the case draft, changed-case protection, role isolation and 1500/650 layouts.
- **Delivery.** Local only, schema remains 0055. No production/configuration changes,
  external communication or source report request. URS v0.23, guide and ToDo updated;
  FRS/RA/RTM reconciliation remains pending before the controlled baseline.


CHG-020 C result: **572 tests passed**, one existing Starlette/httpx deprecation
warning; Ruff and both JavaScript syntax checks pass. Chrome checks additionally
confirm that unavailable session storage blocks navigation from an editing draft
and role changes do not restore another context’s draft. Management from the case
list returns to the list; management opened from an Alert returns to that Alert.
Completed submissions and browser-cache restoration clear obsolete saved snapshots.
Local pilot services reloaded the implementation without resetting review cases or
sending invitations/messages. Production remains at `9c04152`, schema 0054; local
schema remains 0055. Personal template storage/audit rows were not migrated.

### CHG-021 D — Private hosted TEST mailbox (2026-11-26)

Owner reported missing invitation. Read-only inspection verified the End User
invitation was captured on the TEST server at 14:27:54 UTC; the existing button
incorrectly opened the Mac's development Mailpit. This is a hosted UX defect,
not failed SMTP delivery. Preserve the existing invitation and participant access.

Add a same-origin private Operations mailbox for authorised TEST staff only,
with a newest-first list (100 messages), escaped plain-text message/code view and
an invitation action restricted to the configured participant origin. Refuse
production/development access, path traversal, symlinks and oversized messages.
No-store/no-referrer headers protect captured capabilities. No public gateway
route, deletion, external mail or database migration is added. The development
Mailpit link remains unchanged. Review HTTP staff/public refusals and preserve
existing users/passkeys, fixtures, findings, templates and captured messages.

CHG-021 D rollout: committed runtime `e71fd98`, unchanged schema 0055. 32 focused
checks pass; actual authenticated mailbox/detail/invitation UI, corrected link,
cache/privacy headers and private/public denial verified. Existing users/passkeys,
CRM/cases/findings/templates and eleven captures retained byte/row-identically.
Only TEST portal restarted; temporary check session revoked. Deployment evidence
is appended to the hosted TEST record. This corrects technical access to the inbox,
not external email delivery or formal protocol acceptance.

## CHG-022 — End User visibility restricted to requesting Location

Owner decision 2026-11-26: End Users may see only alerts they raised, identified
by one of their own requesting Location IDs. URS-123 (URS draft 0.24),
FRS-EXC-003 and RA-01/04/09 apply. Source/market namespace and current observed,
unambiguous Location assignments are required; conflicting Organisation IDs
refuse access. A missing requesting Location has no organisation-only fallback.
Earlier pack-update locations and manually reviewed export cohorts cannot grant
visibility. Remove the export exception from the shared scope predicate; apply
it to lists, direct reads/templates, findings/batches and notification routing.
MAH and internal NMVO views remain separate. Retain historical records.

Test changes remove the former foreign-export End User expectation; MAH cohort
behaviour remains tested. New scope cases cover second own Location, local IMT,
missing/empty/unknown/foreign Location/context, prior own-location action, explicit
Organisation mismatch and revoked Location assignments. Existing A24 synthetic
record is locally originated at the End User's own Location and therefore remains
visible under this rule; no fixture is silently rewritten or deleted. A24 input
workflow support is a separate issue. Deploy only the committed/tested candidate
to TEST; production remains unchanged.

CHG-022 result: 589 local tests pass; runtime 1198796 installed on TEST with schema
0055 unchanged and 640 hashes verified. Native TEST scope: four own-location
alerts for End User versus six for MAH; reviewed foreign A7s excluded. Existing
users/passkeys/sessions/grants/fixtures/findings/templates unchanged by row hashes.
Development services reloaded; no resets, invitations or external messages. Keep
A24 input support separate: the retained A24 fixture has an own requesting Location
and remains visible. Rollback/evidence recorded in the TEST deployment document.

## CHG-023 — Editable own-location End User A24

Owner reports own-location A24 visible but no input. Root cause: access admitted
the case but `investigation_for` returned no A24 workflow. Implement End User A24
findings/CAPA/comment/template/amendment through the current audited API; state
workflow has no printed-identifier or upload questions and no batch/hold command.
Source/role/current-case checks remain mandatory. Findings do not perform pack
operations or close the Case. MAH A24 editing is outside this increment.

URS-124 / URS draft 0.25, FRS-EXC-013 / draft 0.5, RA-01/04/07/09 apply. Retain
DEMO-A24-1 as the existing local request, now editable. Add a separate idempotent
DEMO-A24-FOREIGN synthetic fixture (DE requester, earlier own Location) without
rewriting or deleting prior records. It must be denied to the End User for reads,
templates and findings. New seeds/local workspace include both; hosted TEST addition
requires confirmed TEST identity and preservation of existing data/access. No PROD
rollout, real NMVS call, external mail or automatic closure is authorised here.

CHG-023 installed on TEST as 3df4191, schema 0055 unchanged, 641 hashes verified.
Seven synthetic cases now include own A24 ID 6 (editable) and foreign A24 ID 7
(denied to End User even with earlier own Location). Native MySQL save/reload/CAPA
and foreign read/template/write checks passed in a rolled-back transaction, leaving
user sessions/findings unchanged. Prior rows/passkeys preserved. Full local suite
and focused scope/template regressions support technical acceptance; formal review
remains open. Runtime evidence and rollback are in the TEST deployment record.

## CHG-024 — Combined Exception investigation history (recorded, not implemented)

Owner expectation 2026-11-26: the Exception Audit trail should show participant
and Hub investigation events as well as NMVO decisions. Inspection confirms the
current route selects only ExceptionReviewEvent. Submitted End User/MAH findings
and comments are retained separately in AlertDeskEvent and are not lost; the view
omits them. AMS Hub history is currently requested live and is not retained as a
local observation/event stream. No combined audit completeness can be claimed.

Target: a chronological, source-labelled Case history of local decisions,
submitted participant progress/findings/CAPA/comments and amendments, published
SMVS updates/requests/reminders where retained, and retained Hub observations.
Distinguish local Case decisions, participant findings and external Hub actions;
keep source actor/organisation/event time and local observation time separate.
Do not invent a local decision from a Hub event, infer a missing actor or deduplicate
local and Hub actions without source identity. Retain immutable Hub evidence and
stable source identities/retry behaviour before representing it as durable audit.
Opening the audit view must not silently trigger remote Hub traffic. The Pack
Audit Trail remains a separate technical pack chronology. Personal template
libraries/drafts are not published Case feedback. Existing system-wide audit and
retention gaps remain open under CHG-003.

Requirements basis: URS-003/053/057/090–094, FRS-CORE-007,
FRS-EXC-004/005/009/010; risks RA-01/04/07/11/14. Plan synthetic Hub fixtures and
source/actor/order/amendment/pagination/failure tests on TEST; no real Hub writes,
new credentials, automatic closure or production deployment is implied. Scope,
FRS/RTM reconciliation, implementation and actual acceptance remain pending.


## CHG-025 — Controlled TEST email delivery (2026-11-26)

Owner-authorised preparation for Nicolas Florin as End User and Reinhold Sojer as
MAH, sender alerts@smvs-gmbh.ch. Add a single dynamic SendGrid template for the
five existing mail types, explicit TEST recipient allowlist and private credentials.
Default capture remains active; do not send invitations as part of configuration.
Retain delivery attempts/outcomes before/after provider calls without storing
capabilities or codes. Accepted is provider acceptance, not proof of delivery.
Schema 0056 adds an isolated receipt table and refuses destructive downgrade when
receipts exist. Contact email changes invalidate old access by contact version;
findings, templates, passkeys and synthetic source data remain.

URS-125 → FRS-EXC-014 → RA-01/04/07/14. See
[setup and activation](../deployment/ALERT-DESK-SENDGRID-TEST.md). Automated checks
are supporting evidence; actual recipient delivery and owner acceptance remain
pending until the private key and active template are configured. Production unchanged.


## CHG-026 — Owner-supplied product logos (2026-11-27, local only)

Replace approximated header lettering with the supplied Alert Desk wide PNG,
retain the narrow PNG for future placements, and use the Operations PNG on white
sidebar/sign-in surfaces. Original images remain byte-identical; no AI redrawing.
Explicit brand-file allowlists and same-origin image CSP support participant
gateway and staff preview rendering. Authentication and case scope are unchanged.
39 targeted tests passed, including same-origin CSP/logo serving and unknown-file
refusal; Chrome desktop/mobile and Operations sign-in checks provide visual QA.
No schema/messaging/process requirement change; no TEST/PROD rollout authorised
by this local implementation. Email template branding is separate from this change.


## CHG-027 — TEST logo rollout and invitation-template correction (2026-11-27)

Owner authorises TEST rollout of CHG-026 logos, preserving existing End User/MAH
contacts, assignments, access sessions, passkeys, findings and SendGrid settings.
No fixture reset or contact rewrite. Schema remains 0056. The observed email CTA
resolved to codex-workspace-link.invalid; application payload already supplies the
real configured-origin URL. Mail Send key cannot read/edit templates (HTTP 403).
Prepare corrected HTML/plain-text assets for owner activation in SendGrid UI.
Add backwards-compatible message_text without duplicate destinations plus the
public TEST brand asset URL. Keep original message for the currently active
template until it is replaced. No external message is sent by rollout.

49 targeted mail/gateway/preview/workspace tests passed; transport lint passed.
A24 MAH scope is not changed in this increment. Owner requested the EMVO definition
and responsibilities before deciding: EMVO-00402 v3, pp.36–37; EMVO-00306 v2,
pp.15–16 (MAH investigation conditional on own cause or specific End User/NMVO/NCA
request). Conditional MAH workflow remains a proposal pending owner decision.

Sources: https://emvo-medicines.eu/wp-content/uploads/EMVS-Alerts-and-Notifications.pdf
and https://emvo-medicines.eu/wp-content/uploads/Best-Practice-on-Alert-Handling.docx.pdf.


## CHG-028 — Conditional MAH A24 investigation (2026-11-27)

Owner accepted the proposed EMVO-based conditional workflow after reviewing
EMVO-00402 v3 and EMVO-00306 v2, pp.15–16. URS-126 → FRS-EXC-015. Use an explicit
information/no-request state, enable on a correctly scoped current-source NMVO
response request or attributed own_cause declaration, and retain independent
findings/CAPA/comments without pack or NMVO-decision changes. Reuse existing
response/event storage; no schema migration or fixture rewrite. No automatic mail.

Risks RA-01/04/07/09: silent non-functioning MAH UI, mistaken universal duty to
investigate, stale/foreign-organisation requests granting entry and unrecorded
self-initiation. Mitigate by explicit UI state, source/organisation-bound requests,
verified access, persisted declaration, server validation and closed-case checks.
Supporting tests: test_a24_participant.py covers default denial, request scope and
source changes, own declaration, CAPA, repeat-safe writes, invalid commands and
unchanged End User Location restrictions. Formal acceptance remains owner-led.


## CHG-029 — Email-first participant passkey and Magic Link sign-in (2026-11-27)

Owner authorises implementation locally and TEST rollout, reusing the existing
SendGrid template ID. URS-127 → FRS-EXC-016 → RA-01/04/07/14. Permanent entry,
mailbox recovery, discoverable user-verifying passkeys, current-grant binding,
neutral responses/rate limits, explicit single-use link confirmation, fresh-proof
key management and revocable independent eight-hour sessions. Existing staff
identity, source/CRM data, findings, invitation/code access and TEST mail config
are preserved. Add schema 0057; no PROD rollout.

Initial source reconciliation: local/remote Git 2612187, TEST application c20f2f1
plus its later documentation-only deployment record in Git. Preserve the owner's
additional trailing newline in the text template. Supporting local tests/browser
checks and deployment/rollback boundaries are described in
[the login guide](../deployment/ALERT-DESK-PARTICIPANT-LOGIN.md). Formal owner
acceptance of actual devices, delivered links and recovery remains separate.


## CHG-030 — MAH task visibility and My account (2026-11-27)

Owner authorises local implementation and synthetic TEST deployment, including
My account. URS-128 → FRS-EXC-017 → RA-01/04/07/09/14. Restrict default MAH cases
to A2/A3/A52; require current-source matching request/own-side evidence for
A7/A24/A68. Supersede CHG-028's default informational A24 visibility. Preserve
source/product/Location ownership and all existing evidence. Integrate compact
My account, optional setup, enrolment confirmation and contextual fresh-proof
reauthentication. Schema remains 0057; existing mail configuration/template and
real TEST contacts/credentials are retained. PROD excluded. Supporting evidence:
[deployment record](../deployment/ALERT-DESK-MAH-ACCOUNT.md). Owner acceptance and
formal QMS approval remain separate.


## CHG-030 B — Guided MAH upload outcome (2026-11-27)

Reported ambiguity: disabled not-my-side outcome after Still investigating with
unanswered upload check. Add contextual upload-prerequisite explanation, without
relaxing validation or automatically selecting a finding. FRS-EXC-004, RA-04/09.
Local preview/workspace regression: 25 passed. Isolated Chrome exercise covers
amendment, prerequisites and reload. Commit before development/TEST restart;
no schema/data migration or external email. Protected TEST backup/hash/process
verification under `evidence/upload-guidance-*`. Owner acceptance remains open.


## CHG-031 — Findings, measures and participant evidence (2026-11-27)

Owner approves direct MAH A2/A3 findings and measures-focused clarification;
comments and attachments optional. Preserve alert-specific End User comparisons
and process/technical questions. URS-129 → FRS-EXC-018 → RA-01/04/07/09/14.
Schema 0058 adds retained participant evidence with grant/source/organisation
scope, bounded files and repeat-safe writes. Preserve existing source, classified
findings, credentials, contacts and SendGrid configuration. No automatic case
closure or Hub write. Develop/test/commit before TEST deployment; protected backup
and original-table reconciliation. Formal acceptance remains owner-led.


## CHG-032 — English QA security assessment and production applicability (2026-11-28)

Owner requests the security report in English and its inclusion in QA records.
Establish [SAR-001](SAR-001%20Security%20Assessment%20Report.md), draft v0.1,
retain SR28-01–07 and original execution evidence, and link VP-001, RA-001 and
RTM-001. Keep the previous technical-report path as an English reference to the
canonical QA report. Record the owner's separate production Jelastic environments:
Connect is the primary intended public application entry; Operations and the
database have no public IP. Distinguish this owner statement and historical design
records from independently re-tested production controls.

Do not transfer shared-host TEST findings or Alert Desk component behaviour to the
distinct production registration relay without evidence. Add proposed private API,
database, alias/IPv6, credential and administration-boundary verification. Finding
closure, remediation, residual-risk acceptance and document approval remain open.
Documentation only: no application/configuration change, new attack execution,
production access or deployment. Local links, retained evidence consistency and
Git diff checks are the applicable verification; application tests are not rerun.


## CHG-033 — Production rollout preparation and firewall verification (2026-11-28)

Owner requests Operations/Connect production deployment and subsequent tests.
Read-only PROD preflight confirms source `9c04152`, schema 0054, running services,
least-privilege runtime grants, public route handling and a new production
segmentation finding SR28-08: both Connect nodes reach the private database on
3306; its firewall permits all IPv4 sources. Local MySQL on Connect is an
unresolved service-inventory item. Preserve database peer dependencies before
changing firewall rules. Draft target rule matrix and production deployment
prerequisites are recorded in the
[preflight](../deployment/PRODUCTION-PREFLIGHT-2026-11-28.md), with secret-free
[evidence](evidence/production-preflight-2026-11-28.json).

Current Alert Desk supports development/TEST, loopback private API and TEST-only
mail. A production split-node implementation, explicit activation, verified TLS,
backup/recovery and schema migration remain required. Committed candidate
archives prepared locally only. **No PROD deployment, migration, backup,
configuration change, mail or firewall mutation has occurred.** Existing services
continue running. This record does not close earlier findings or approve release.


### CHG-033 verification update — owner-applied firewall rules

On 2026-11-28 at 12:24 UTC, read back source-specific primary-DB denies for both
Connect nodes and absence of NGINX 5000/25 allowances. New Connect→primary DB
connections fail, Operations `SELECT 1` succeeds, original services remain
running, application→private API connects and public registration root is 200.
[evidence](evidence/production-firewall-verification-2026-11-28.json).
VerifyIt is a required additional DB consumer; its source identity and direct
access test remain pending. General DB allowance retained after the two denies.
Partial SR28-08 mitigation only; no application rollout, migration or test mail.


## CHG-034 — Explicit split-node production participant boundary (2026-11-28)

Following the owner's rollout instruction, implement development-side production
support without using TEST mode: default-off production gate, participant API
mounted on existing private TLS listener, source allow-list and independent bearer,
verified fixed HTTPS/CA target and explicit trusted-edge IP handling. Package a
minimal Connect gateway without DB/mail code or credentials; retain registration
paths and limits. Separate production SendGrid labelling while retaining template,
recipient allow-list and durable-delivery controls; production capture mail denied.

Address SR28-03's demonstrated single-source/unknown-email exhaustion paths with
per-source gateway admission and eligible-only shared mail budgeting. Distributed
load and targeted account throttling remain outside this closure claim. Retain
source/role/session/evidence rules, default-off gates and synthetic-workspace limits.
Trace existing URS-002/006/056 and FRS-CORE-001 / FRS-EXC-003/012 to RA-01/08/12.
76 targeted tests and the full 641-test development suite passed; one existing
Starlette TestClient deprecation warning. Changed boundary code passes Ruff.
See [production deployment inputs](../../deploy/alert-desk-production/README.md).

These are development results. PROD source transfer, migration, backup/recovery,
private staging, template confirmation and public activation must be recorded
separately; no completed rollout or live-email test is implied by this record.

### CHG-034 staging evidence and shared-template prerequisite

Gateway `f563afe` is staged on Connect with 32 verified files and a separate venv;
isolated production-mode smoke uses mocked backend transport and no live account
or mail. Existing 399 Operations source hashes match and protected source/config
plus consistent DB backups complete; checksum/gzip verified, restore not rehearsed.
No running application source/config, schema or public route was activated.
Shared-template compatibility adds `is_production` with TEST fallback; 12 mail tests
pass after that delta. Actual template GET returns 403, so provider template/layout
review remains an external prerequisite. See
[preparation record](../deployment/ALERT-DESK-PRODUCTION-PREPARATION.md) and
[evidence](evidence/production-boundary-preparation-2026-11-28.json).


### CHG-034 existing SendGrid credential reuse authorised

Owner confirms the same API access may be used on PROD. Stage the existing key,
Template ID and verified sender privately on Operations; no Connect copy, active
service update, recipient activation or mail. Local settings validation passes.
Authenticated template recheck returns 403, leaving corporate-template readiness
unconfirmed; do not infer mail-send failure or expand permissions. This express
service-key reuse does not authorise participant identity/passkey or bearer reuse.
[Evidence](evidence/production-sendgrid-reuse-2026-11-28.json). No source change;
application tests not repeated for this inactive configuration/documentation step.

## CHG-035 — Authorised production activation (2026-11-28)

Owner confirms the existing shared SendGrid template has been adapted and earlier
authorises reuse of the same API access/Template ID. Proceed with Operations and
public Connect participant activation. Retain `ENVIRONMENT=production`, existing
staff credentials and real CRM/source data. Keep private API bearer independent
and minimal gateway without DB/mail credentials. Initial mail allow-list is the
two previously named owner-trial recipients; it grants no participant access and
no unsolicited acceptance email is authorised. No TEST data/passkeys are copied.

Review additive schema 0054→0058; use a temporary schema-scoped migration identity,
then revoke it. Preserve source/config/DB backups and the old Python environment;
rollback application/config without deleting newly retained tables. Build separate
Operations runtime using the recorded constraints and run tests against isolated,
unreachable fixture configuration before activation. DEV certifi updated to
2026.11.20 with a patched minimum in main requirements (SR28-05); 641 tests pass.
Public proxy activation follows private API/source/credential and health checks;
verify syntax before reload. VerifyIt/other schemas remain outside migration.
Execution source/schema, preservation checks, dependency versions, backup details,
service state, bounded security checks and remaining acceptance must be recorded
after installation. This is the committed rollout scope, not a completion claim.

### CHG-035 launch-path check

Before activation, explicitly anchor the standalone participant launcher to its
release root so `app` imports work when Python starts the nested script directly.
Retain credential clearing and loopback binding. Extend the boundary regression;
12 production-boundary tests and Ruff pass. No live process changed by this fix.


### CHG-035 executed production rollout

Install source `8951969bdcf576185a9950c899eafab886abcf18`, schema 0058; verify 430
Operations hashes and 32 gateway source/assets. Original 70 data-table counts and
29 protected fingerprints match; temporary migration user removed and runtime
DML-only grants retained. Existing registration source matches ten candidate
hashes. Operations and public Connect `/alerts` are active with explicit PROD
gates, private TLS/source/bearer separation and no TEST identity migration.

641 DEV tests pass; final hosted isolated execution has 637 passes/four explicitly
excluded SQLite 3.34.1 downgrade cases. Native MySQL forward migration verified.
Source/config/native DB backups are retained, checksum/gzip verified; restore not
rehearsed. Public negative-scope/origin/host/token checks and SendGrid sandbox 200
are supporting evidence, not full role/browser/delivery acceptance. No email was
delivered or participant account/finding created by acceptance tests. Normal
synthetic unknown-address auth throttling was exercised.

SR28-08 remains partial: direct MySQL nodes denied, ProxySQL 220547/220548 still
reachable from Connect. Owner Jelastic rule action remains required. See
[execution and rollback](../deployment/ALERT-DESK-PRODUCTION-2026-11-28.md) and
[evidence](evidence/production-rollout-2026-11-28.json). Formal approval open.


### CHG-036 — Owner-authorised synthetic production smoke data

Explicit owner request overrides the earlier no-synthetic-PROD-data default only
for the isolated `smvs-production-smoke-20261128` namespace. Add three SMOKE-code
products, eight cases and dedicated fictional MAH/End User CRM identities; retain
normal publication pointers, SAI records and existing real contacts. No generic
TEST seed, environment change, participant session or automatic invitation/mail.
Five new regression tests exercise preservation/idempotence, role and requesting
Location scope, central NMVS/Hub exclusion, participant labels and protected staff
views. Source-only schema-0058 deployment; execution evidence is recorded after
installation. See [scope and reversal](../deployment/PRODUCTION-SMOKE-DATA-2026-11-28.md).


CHG-036 executed: application `e5cc5887`, unchanged schema 0058, 434 Operations
and 32 gateway hashes verified. Three products/eight cases committed; original
rows checked across 44 tables with 38 fingerprints unchanged. Current publication
pointers and SAI counts retained; MAH sees five cases and End User six. DEV 646
passes, hosted five passes, eight native staff case renders and two scoped
invitation renders. No grant/session/finding/email created; invitation rows stay
Not invited. Owner browser/delivery acceptance remains pending. See
[evidence](evidence/production-smoke-2026-11-28.json).


### CHG-037 — Shared participant navigation and synthetic context

Owner reports inconsistent template navigation/layout and missing My account
SMOKE notice. Reuse participant navigation on cases/templates/account, migrate
templates to the existing workspace styles, expose the verified CRM synthetic
marker in the authenticated account response and retain empty-list context.
No authentication, findings, template ownership, mail or schema changes. Regression
checks cover both roles and all three pages; Chrome layout checks cover 1440 px
and 390 px with one active tab, six matching links and no horizontal overflow.
Commit before deploying to TEST and PROD; retain source/configuration backups and
verify unchanged participant data/configuration. Formal acceptance remains open.


CHG-037 executed from `7345a71d` on DEV, TEST and PROD, schema 0058 unchanged.
646 local tests, 34 targeted tests and five isolated hosted regressions on each
server pass. TEST 711 hashes/all 80 table fingerprints and PROD 434 Operations/32
gateway hashes plus 36 protected table fingerprints verified. Private configuration
and existing findings/passkeys/sessions retained; no external messages or fabricated
hosted sessions. Shared navigation/banner browser checks cover desktop and mobile.
See [execution](../deployment/PARTICIPANT-WORKSPACE-2026-11-28.md).


### CHG-038 — Visible email sign-in request feedback

Owner reports that the existing bottom-of-page status is easily missed. Move it
into the active sign-in/confirmation panel, style/focus success and error feedback,
show pending progress, block duplicate submissions and restore controls afterwards.
Preserve the entered email and neutral account-existence response. No backend,
SendGrid, authentication or schema change. Local participant-login suite: 19 pass.
Chrome 1440/390 px checks pending state, one request on double submit, focused
confirmation, retained email, retry after error, HTML email validation and visible
expired-link feedback. All requests use a disposable local mock; no real mail.
Commit source before DEV/TEST/PROD deployment; retain source and configuration
rollback evidence and existing participant records.


CHG-038 executed from `7256e053`: DEV, TEST and PROD serve the new feedback
panel with matching committed JS/CSS. TEST 713 hashes/all 80 table fingerprints
and PROD 434 Operations/32 gateway hashes plus 36 protected fingerprints verified.
19 local and 19 hosted login tests pass; browser progress/success/error/retry and
passkey-cancellation checks pass. Existing schema/configuration/data retained;
no real mail or hosted participant sessions created.
See [execution](../deployment/LOGIN-FEEDBACK-2026-11-29.md).


### CHG-039 — Approved dropzone and sign-in mail limit feedback

Owner approves the dropzone proposal and reports missing sign-in mail. Implement
queued multi-file uploads, local raster preview, clipboard and mobile capture with
existing server boundaries; allow only blob: image previews in CSP. Preserve
submission keys across uncertain retries and protect double submission/partial
success. No attachment API/schema/storage/ownership change.

Read-only PROD evidence shows five address-budget attempts, three sign-in mails
accepted and two suppressed by the existing three-per-15-minute limit. Expose an
address-independent 429/Retry-After for exhausted budgets; return it outside the
committed counter transaction. Do not change limits, MFA, sessions, mail keys or
SendGrid template. Use Open Alert Desk wording. Regression covers known/unknown
address parity and expiry recovery, plus existing attachment guards.

646 tests under tests/ pass; 35 targeted checks pass. An initial broad collection
also imported ignored local *_test.py deployment helpers. Installed-release
guards aborted before mutation; TEST/PROD remained 7256e053. Rename the local
helpers and restrict collection to tests/. This incident is separate from passing
application verification; no uncommitted deployment occurred. Retain rollout and
rollback evidence for the committed candidate on DEV/TEST/PROD.


CHG-039 executed from `1a6d2cb1` on DEV, TEST and PROD. TEST 715 hashes/80
original table fingerprints, PROD 434 Operations/32 gateway hashes and 36 protected
fingerprints verified. Configuration/schema/MFA/session policy retained. 646 local
application tests and 35 targeted local/hosted tests pass; browser upload/retry,
limits and quota UI checks pass. Public source bytes/CSP match; no real mail or
hosted participant sessions created. The expanded hosted fixture harness uses
explicit dummy DB settings, never production/test database credentials.
See [execution](../deployment/DROPZONE-AND-MAIL-LIMIT-2026-11-29.md).


## CHG-040 — Passkey-only participant access and Operations recovery (2026-11-29)

Owner authorises the medium-effort packages after the NMVS Alerts URS comparison.
The VerifyIt identity/rights integration is expressly a separate later package.
The Swiss workflow has no NCA account or NCA inspection. MAH findings cannot close
a local case. External collaboration remains documentable without giving a foreign
NMVO or Swissmedic system access. No general third-party API is introduced.

- Invitation plus mailbox code now creates a 15-minute setup-only session. It may
  display My account and enrol a user-verified resident passkey, but cannot read
  cases, findings, templates or attachments. Successful registration revokes the
  setup session and rotates to an eight-hour participant session. Passkey changes
  still require recent proof (ten minutes for ordinary sessions).
- Returning sign-in requires WebAuthn user verification. Retired magic-link and
  scope-selection endpoints cannot mint sessions; the public form no longer offers
  email sign-in. Expired/old links direct the person to passkeys or SMVS recovery.
- Operations NMVO/admin staff can resend setup only while no passkey exists, or
  explicitly reset access after recording an identity-check/recovery reason.
  Reset revokes scoped sessions/keys and rotates the invitation binding; stale
  forms are refused. Revocation commits before mail delivery. Failed delivery is
  reported and can be retried. The existing SendGrid dynamic template is reused.
- Schema 0059 clears old session proofs, single-case capability hashes and outstanding login challenges, preserves
  registered credentials, and retains an activation audit event for populated
  stores. People with existing passkeys can sign in again. People without one need
  an Operations-issued setup invitation. A populated-store policy downgrade is
  refused; rollback must not reactivate old mailbox sessions.
- Last-passkey removal is refused until a replacement is enrolled. Legacy fixture
  sessions were converted to explicit isolated SQLite test sessions; no runtime
  fallback accepts the old invitation-session field.
- Evidence: cryptographic registration/assertion tests, replay/wrong origin/UV/
  scope/revocation checks, setup boundaries, expiry, recovery, migration retention,
  and an actual Chrome virtual-authenticator journey. Browser mail is intercepted
  locally; no live invitation or NMVS operation is sent by these tests.

## CHG-041 — Open Alert Desk from VerifyIt scan history (2026-11-29)

- The iOS transaction detail offers Open in Alert Desk for a usable Alert ID in
  TEST/PROD. Environment-specific fixed origins keep TEST separate. Local mobile
  development has no link until a suitable development gateway is configured.
- Browser navigation carries only Alert ID. It does not carry patient data, device
  tokens or NMVS credentials and does not authenticate the person. The Alert Desk
  still requires its own passkey and current CRM End User/location permissions.
- An authenticated private resolver uses exact Alert ID within the current source
  namespace and permitted requesting locations. Unknown, ambiguous, foreign and
  delayed imports give the same neutral retry page. Visiting does not create a case.
- A bounded, fixed-route return cookie retains the destination through sign-in and
  initial setup; there is no arbitrary return URL. Existing VerifyIt API contracts
  are unchanged. Secure VerifyIt-based sign-in remains unimplemented by design.

## CHG-042 / CHG-002 — Audited automatic Hub closure reconciliation (2026-11-29)

- Administrator-controlled opt-in, default off, with persisted/audited configuration.
  The normal import worker processes at most five candidates per tick under a
  persistent lease; the manual-only worker does not poll Hub. HTTP happens outside
  local business transactions. Minimum per-alert interval is configurable (60 to
  86,400 seconds, default 300); backlog means this is not an end-to-end latency SLA.
- Each local exception currently represents one exact source Alert ID. Closing one
  alert never closes its similar/batch peers. Only an available overall Hub Closed
  status authorises local closure. Party findings/party Closed, missing IDs,
  unavailable/unknown states and errors cannot close cases. Source or local-review
  changes during HTTP retrieval invalidate the pending automatic action.
- Schema 0060 retains timestamped Hub observations including source version,
  environment, supplied history/actor/reason and local action. Closure is a local
  review event attributed to AMS Hub reconciliation; existing local manual closure
  is not overwritten. No Hub or NMVS writes and no pack release are performed.
- Locally auto-closed cases remain eligible. A subsequently confirmed non-Closed
  overall Hub status creates a local To do review task, retaining prior closure in
  the history. A missing/unavailable status never triggers reopening. This is the
  conservative review response, not full CHG-004 change-feed synchronisation.
- TEST/development do not poll the production Hub connection. Hub settings must be
  supplied for the intended environment before activation. Full external Hub
  findings/comment/attachment synchronisation remains outside this package.
- Qualification: disabled/default/environment separation, party-vs-overall state,
  missing/timeout/unknown state, repeat closure, independent cases, retained foreign
  attribution, no pack updates, source/policy changes and reopening review task.

These are pilot changes, not approval of the system-validation baseline. Audit
manipulation resistance, five-year retention and recovery qualification remain
tracked under CHG-003. No new granular participant roles or NCA workflow added.


### CHG-040/041/042 executed DEV and TEST checkpoint — 2026-11-29

Application source `8116da5cb4414ff8a905fb2118a121119eab58e6`, schema
`0060_hub_closure`, is installed in development and hosted TEST. Source is pushed
on the existing development branch. PROD remains on application `1a6d2cb`, schema
0058; no production policy, credentials, data, firewall or services changed.

- DEV: verified local Docker MySQL node before migration (not a production tunnel).
  Protected affected-table/CRM SQL backup and the disposable workspace SQLite backup
  preceded the changes. Nine unchanged table projections, credentials and findings
  were verified. The existing loopback API/gateway/workspace and authenticated staff
  portal were restarted preserving private runtime configuration. No findings reset
  or real email. Existing SQLite fixture data was upgraded separately without deletion.
- TEST: 721 committed archive hashes verified. 46 isolated native-host tests pass.
  Protected full database/configuration backup under
  `/var/lib/jelastic/vcs/smvs-operations-test/backups/passkey-packages-8116da5cb441`.
  Its database archive SHA-256 is
  `a059bb9c5e97c90901653e65ba40253c01ed2f5dfa439cb6b98249a088adcaed`.
  Seventy-five table projections preserve business/contact/evidence data; expected
  authentication invalidation is checked separately. The existing enrolled passkey
  remains active. Reinhold and Nicolas remain available as invitation contacts.
- All existing non-AMS runtime configuration, including approved recipients and
  SendGrid sender/key/template, is unchanged. Only the existing UAT Hub connection
  was added privately to TEST, and the audited closure policy enabled at a 300-second
  minimum per-alert interval. A dedicated supervised Hub worker runs without enabling
  NMVS import jobs. Normal mail/API/gateway/portal services run on the new release.
- Actual UAT read probe of a nonexistent synthetic UUID returned Missing without an
  authentication failure. Seven synthetic TEST Alert IDs yielded retained Missing
  observations, with no local closure. Positive closure/reopening is demonstrated
  with controlled Hub fixtures, not claimed as a live external closure.
- HTTPS checks confirm passkey-only sign-in, scan return-cookie security, invalid-ID
  rejection, old magic/single-case-link refusal, exact-Origin enforcement and protected
  account/staff paths. Actual launcher subprocesses verify the gateway receives no
  DB/AMS/SendGrid keys and the Hub worker receives DB/UAT only, no SendGrid/participant
  bearer. `/proc` initial environment was not used as proof of Python's updated env.
- Verification sends no external email and performs no Hub/NMVS write. Local tests:
  658 pass; seven targeted iOS simulator tests and real Chrome virtual-authenticator
  journey pass. The iOS changes remain in the VerifyIt development working tree under
  its no-unrequested-commit rule; the app is built/tested, not distributed or installed
  to the owner's phone. Pre-existing README/scheme/QA edits are preserved.
- Initial schema-test expectations and isolated verification-harness environment
  parsing were corrected before final evidence. A DEV helper initially lacked its
  import path and was rerun with PYTHONPATH before any migration. These failed
  preparation attempts are not counted as passed checks.

Rollback must not restart the old email-authentication build or restore invalidated
sessions. Keep TEST stopped for forward repair if a post-migration startup fails.
Existing business evidence and recorded recovery events must survive any repair.
System-validation approval, manipulation-resistant archival/five-year retention,
VerifyIt identity-based login, full Hub change-feed synchronisation and a production
rollout remain outside this executed checkpoint.


## CHG-043 — Source explanation, participant original data and shared footer (2026-11-30)

- Owner requests more pack details, Original data, and a slim three-column footer.
  Use NMVS `eventMessage` as the original operation-code explanation. Do not infer
  text from alert type or relabel generic guidance as evidence. If absent, state
  that NMVS did not supply the operation-code message. Supporting evidence is
  separate and requires actual batch-reference or correlated Pack Audit data.
- Add supplied/stored expiry, stored batch, pack/target state, transaction ID,
  source market, business process, API version, intermarket/manual-entry flags.
  Preserve original values and explicit missing data. SAI remains the displayed
  product/MAH source; original NMVS product name is labelled only on Original data.
- Original data is a current-CRM/location/namespace/role-checked read-only projection,
  not a raw unfiltered payload export. Explicit allowlist excludes future unknown
  fields, client/user-agent data and other locations' identifiers. Only the End User
  receives their own originating organisation/location fields. Setup, revoked and
  foreign-case access is refused; HTML in source strings remains escaped.
- Shared footer for active Operations, Alert Desk and Connect/confirmation pages:
  SMVS GmbH | Baarerstrasse 2 | 6300 Zug | alerts@smvs-gmbh.ch; build version;
  copyright 2026. Three columns in one row on wide screens, responsive wrapping on
  phones. One shared CSS/template; no inline styles or new Connect dependencies.
  Public distribution allowlists include only the helper/footer assets and retain
  isolation from core, models, database drivers and credentials. Connect archive
  carries its own content-based build identifier; committed gateway/TEST releases
  display the source commit. Unknown versions are not invented.
- SSH read-only diagnosis of `gate.jpc.infomaniak.com:3022`: JSSHProxy selects
  `curve25519-sha256`. The OpenSSH post-quantum warning concerns the provider SSH
  gateway's key exchange. App/Nginx/Apache changes do not upgrade that gateway.
  No SSH algorithm, warning suppression, firewall or provider configuration changed.
  Reference: https://www.openssh.org/pq.html (checked 2026-11-30).
- Local qualification: 661 application tests passed, including added source-scope,
  redaction, setup/revocation and source-message escaping checks. Packagers are
  checked in isolation. No schema, auth policy, SendGrid settings or business data
  migration. Browser review and actual environment rollout are recorded separately.


### CHG-043 executed DEV/TEST checkpoint — 2026-11-30

Final application `bc75b393315d9a8c2433b6da746ab86a5c63b5dd`, schema 0060
unchanged, is installed in DEV and TEST. The preceding source `9994c7c` introduced
the feature; `57a80ae` supplies footer CSS in staff previews/local workspace;
`bc75b39` retains already-validated flattened pack values when a raw field is absent.
No original payload is reconstructed or altered by that display fallback.

- 661 full local application tests passed. The footer-route adjustment passed 48
  relevant checks and the final display fallback passed 19. Forty isolated tests
  passed on the TEST host, including source-data scope/escaping and public Connect
  distribution isolation. The new helper has no core/database dependency and adds
  no templating dependency to the stateless Connect service.
- Chrome with a native virtual authenticator again exercised onboarding/sign-in,
  original-data navigation, mobile layout and the actual CSP stylesheet. At 1440 px
  the footer is one row and 37 px high; at 390 px it wraps without horizontal overflow.
  Inspected desktop/mobile screenshots are retained in ignored local QA working files.
- TEST: 727 archive hashes and all 81 table fingerprints preserved at the source-only
  transition. Runtime JSON is byte-identical; UAT worker, existing keys, role/contact
  assignments, SendGrid configuration and evidence remain. Five supervised services
  run on the final source. Protected previous manifest/config/source references:
  `/var/lib/jelastic/vcs/smvs-operations-test/backups/footer-original-data-bc75b393315d`.
  The earlier 57a80ae checkpoint has its own retained backup.
- Actual HTTPS login/access/list entry renders Version bc75b393 and the contact/footer.
  CSS bytes match the development source. Unauthenticated original-data and public
  staff paths remain refused. TEST Operations login through localhost:8025 and DEV
  staff login show the same version; local workspace footer CSS returns successfully.
  No live participant email was sent. No schema, API credentials or business data
  migration occurred. PROD and the production Connect deployment were not changed;
  Connect footer support is implemented/packaged/tested but not published there.
- Existing source lookup tests were not weakened: the first full run caught the
  missing footer helper in the Connect package allowlist. The package was corrected
  and the full isolation test then passed. A local browser render caught the need
  for the corresponding staff-preview/workspace stylesheet routes; these were
  corrected and qualified before the final checkpoint.

This is technical pilot evidence, not QMS approval of audit protection or retention.


### CHG-043 compact pack details — 2026-11-30

Owner selects exactly twelve pack-detail fields: Product code, Submitted batch,
Submitted serial number, Attempted operation, Product code scheme, Submitted expiry
date, Stored batch, Stored expiry date, Reported pack state, Requested target state,
Source market and Business process, in that order. Remove Transaction ID, API version,
Intermarket and Manual entry from this summary. Operation code remains with Alert
explanation and the allowed original fields, rather than adding a thirteenth detail.
The original-data allowlist, values, permissions, persisted source and schema remain
unchanged. This is a display-only refinement of CHG-043.


Compact-details checkpoint: application a159cf4ba00d1d9f336d56ef2076bdce6371ba31
is installed in DEV/TEST, schema 0060 unchanged. Nineteen relevant local tests and
40 isolated hosted tests pass. The disposable authorised case renders exactly the
12 selected dt labels in order. TEST verifies 727 archive hashes, all 81 unchanged
table fingerprints and byte-identical runtime configuration. Five services running;
HTTPS footer identifies a159cf4b. Protected backup:
`/var/lib/jelastic/vcs/smvs-operations-test/backups/compact-pack-details-a159cf4ba00d`.
No mail, data migration or production change. The initial visual probe used an
ineligible foreign fixture and was repeated against an authorised local fixture;
it was not treated as a display failure or a passed scope bypass.

## CHG-044 — Grouped pack evidence and role-safe Location/PLU (2026-11-30)

Owner approves the final visual proposal for DEV and TEST only. Group pack
identity, submitted/stored values, attempted operation and Location/PLU; retain
transaction context as a disclosure. Add country flags alongside source codes
and recognised country names. Flags do not replace source codes. Missing values
remain explicit; no authenticity or successful state change is inferred.

Names are projected only for the End User's confirmed own Location, using the
existing observed organisation/location/namespace checks. MAHs never receive
End User names or source/PLU location IDs. PLU equality additionally requires a
known matching market; missing context remains Unknown, not a match. Foreign
locations stay anonymous. No directory lookup of another participant is added.
Existing Operations source details and staff authorisation remain unchanged.

Original data uses a shared two-column API field / Original value table, inline
and on its existing protected route. Preserve original values and escaping. Add
PLU market/timestamp to the scalar allowlist; expose a PLU ID only to the End User
when it is their own source location in the same market. Client/user-agent,
foreign location IDs and unknown fields remain excluded. SAI product matching,
case membership, onboarding and finding/closure workflows remain unchanged.

Source-only change, schema 0060 unchanged. No environment, SendGrid, source-data,
attachment or business-record migration. Deployment must use the committed tested
candidate, verify the existing TEST source manifest/configuration/schema, retain
rollback references and compare data fingerprints while services are stopped.
Production is outside this rollout. This is technical pilot evidence, not QMS
approval. Test and executed deployment results are appended after verification.

CHG-044 development qualification: 667 tests passed in the complete `tests/`
suite; the new six role/market combinations verify own names, anonymous MAH
views, foreign-market ID collisions, unknown PLU and original timestamp retention.
Unknown/private fields and foreign location IDs remain absent from both views.
Original values load on disclosure through the existing protected route, retaining
its source-message boundary and a visible error/retry state. No unfiltered source
payload is embedded in the initial case HTML. Browser results and rollout follow.

Chrome qualification passed against a disposable synthetic SQLite workspace with
no live email: native virtual-authenticator setup/passkey sign-in, protected
original-data navigation and on-demand inline source-table loading. Desktop
1440 px and mobile 320/390 px have no horizontal overflow; flags, own Location,
PLU timestamp and same-location label are present. Inspected screenshots and
machine-readable results are retained in ignored tmp/pack-overview-2026-11-30.
The footer remains one row / 37 px on desktop. The first new DOM wait probe
returned an element instead of a Boolean; after correcting that probe, the
complete browser flow passed without an application change.

### CHG-044 executed DEV/TEST checkpoint — 2026-11-30

Application d1a45ccfee31dcc5a779c9f5512825542d1149d5 is installed on DEV and
TEST; schema remains 0060_hub_closure. Restarted DEV's private API, participant
gateway and authenticated Operations portal with their preserved process
configuration. The separate disposable 8021 workbench was not reset. The QA-only
8046 browser fixture was stopped after verification.

TEST preflight verified the previous a159cf4b release against its retained source
manifest. Deployment verified 729 committed archive files, 46 isolated native
host tests and all 81 identical database table fingerprints at the service-stopped
transition. Runtime JSON is byte-identical. Five supervised TEST services are
running from the candidate release. Existing passkeys, invitation contacts,
findings, attachments, UAT worker settings and SendGrid configuration are retained.
No migration, source refresh or external email was triggered.

Actual HTTPS checks confirm the TEST login/footer version d1a45ccf, exact deployed
case.css/case.js hashes, and unauthenticated original-data refusal (404). The same
checks pass for DEV; private Operations logins on DEV 8012 and TEST tunnel 8025
identify the same application version. Full technical results remain under ignored
tmp/pack-overview-2026-11-30. Protected server rollback references/config/manifest
and pre-transition fingerprints:
`/var/lib/jelastic/vcs/smvs-operations-test/backups/pack-overview-d1a45ccfee31`.
To roll back, restore the preceding a159cf4b current release and retained manifest,
then restart the TEST services; retain current business data and configuration.
No database downgrade or stale data restore is needed for this source-only change.

Production/production Connect are unchanged. The documentation checkpoint commit
adds this executed record only; DEV and TEST application files match d1a45ccf.

### CHG-044 correction — complete retained demo values (2026-11-30)

Owner observes that DEMO-A7-1 Original data only shows attemptedOperation. Read-only
TEST diagnosis confirms that its synthetic evidence JSON contains exactly that one
field and has no retained staging row. Ten other public values are retained as
mapped exception columns. The strict raw-JSON projection omitted these values.

Keep raw source values authoritative, including explicit null/false/empty values.
For absent keys only, show the available allowlisted exception-column values and
mark each such row Stored exception field. The source-table note identifies the
incomplete original API payload; these are not reconstructed original values.
Mapped timestamps use UTC ISO format with the same provenance label. Do not use
SAI names, normalised GTINs, CRM data, observed timestamps as alert timestamps,
private IDs or arbitrary attributes as original-value fallbacks. Foreign Location
IDs and unknown fields remain withheld. No source JSON or persisted data is changed.
The same shared table/notice is used by the separate page and inline disclosure.
DEV/TEST source-only correction on unchanged schema 0060; PROD outside scope.

Correction qualification: 134 Investigation tests pass, including three added
regressions for partial demo projection, End User/MAH redaction, unchanged stored
evidence, raw/null/false precedence and unsupported-value exclusion. Chrome's
native virtual-authenticator flow and both separate/inline source views pass;
the inline table now contains more than ten rows with the expected retained
serial/batch and provenance labels. Desktop/mobile layouts have no overflow.
Evidence is retained under ignored tmp/original-data-completeness-2026-11-30.

Correction deployed to DEV/TEST from application
492402064db78321b988fc8b0a108ac507b2a778 on schema 0060_hub_closure. TEST
verifies 729 archive hashes, 49 isolated hosted tests, identical fingerprints for
all 81 tables and unchanged runtime JSON. All five TEST services run from the
candidate release. DEV private API/gateway/Operations were restarted preserving
configuration. HTTP verifies both application versions, exact CSS/JS hashes and
unauthenticated original-data refusal. No source refresh, external mail, schema
change or production update occurred.

Read-only verification against the exact reported TEST DEMO-A7-1 now returns 11
shareable fields for each participant role: the one original JSON field plus ten
explicitly labelled retained exception fields. It confirms alert ID/time/code,
product scheme/code, serial, batch, source market/business process and intermarket
flag, with the original attemptedOperation unchanged. Missing private Location
identifiers are not reconstructed. Raw payload remains one field; all persisted
evidence is unchanged. The complete table is not a claim that this demo retains
all possible NMVS API fields.

Protected rollback references/configuration/source manifests and fingerprints:
`/var/lib/jelastic/vcs/smvs-operations-test/backups/original-completeness-492402064db7`.
Previous application d1a45ccf is retained. Source-only rollback restores that
release/manifest and restarts TEST services, without restoring stale data.
The following documentation checkpoint changes no deployed application files.

## CHG-045 — Manual self-declarations and explicit annual-fee action (2026-11-30)

Owner needs to record a retrospective self-declaration and explicitly calculate
its annual fee. Add New self-declaration (MAH/data year/RX packs/sales group,
optional received date/PO/source reference) and manual-only editing. Lock the MAH
before duplicate MAH/year checks; retain original CSV records. Use the shared CRM
form shell and Actions toolbox. The standard manual base fee remains CHF 1,500.
No draft invitation, email or invoice is created by entry or calculation.

Actions → Calculate annual fee stores inputs, CHF components/total excluding VAT,
tariff version, data/invoice years, UTC timestamp and operator. Repeat calculations
with unchanged inputs are idempotent. Changes to manual data invalidate the current
calculation while retaining its history. Imported billing data/status/source rows
are never rewritten. CSRF and current staff authentication apply; version checks
and SQLAlchemy optimistic updates reject stale edits/actions. The detail page now
shows a retained explicit calculation rather than recomputing one on every GET.

Schema 0061_manual_declarations adds nullable local_data JSON and a version counter
to crm_self_declarations. Migration leaves all legacy values unchanged; downgrade
refuses to discard manual records/calculation evidence. DEV/TEST rollout must retain
backup, old-column projections and configuration. PROD remains outside scope.
Qualification and executed deployment results follow after verification.

CHG-045 development qualification: 680 full-suite tests pass, including new
manual-entry validation/duplicate/CSRF/stale-version, idempotent fee action,
manual edit invalidation, imported-source preservation and migration evidence-loss
checks. The full migration-chain comparison includes 0061. Chrome on an isolated
SQLite fixture exercised manual creation → Actions toolbox → CHF 38,600.00 net
calculation → manual correction → invalidated result. Desktop 1440 and mobile
390/320 px show no horizontal overflow; operator/time and data/invoice years were
verified. No external mail or real CRM record was created by these checks.

### CHG-045 executed DEV/TEST checkpoint — 2026-11-30

Application fdf8b9eda0fa90f0deae2b3c10003d1f6d608469 is installed in DEV/TEST
on schema 0061_manual_declarations. DEV migration retained a protected declaration/
schema SQL backup and verified every pre-existing declaration value unchanged;
local_data starts NULL and version starts 1. The first local migration invocation
lacked the project import path and stopped before database access. It was rerun
with the correct project path; final schema, health and authentication checks pass.
DEV API/gateway/Operations run the committed application with preserved configuration.

TEST verifies 734 source/support hashes and 68 isolated native tests. A protected
full database SQL backup was retained before migration. All 80 data-table
fingerprints over pre-existing columns match; only the schema marker and the two
new declaration columns are excluded from that comparison. New columns are NULL/1
on pre-existing rows. Runtime JSON is byte-identical; all five services run from
the candidate. No invitation, external email, Tally or Bexio action was triggered.

Actual TEST MySQL verification created, calculated and corrected a synthetic
manual declaration inside a transaction that was fully rolled back. It verified
CHF 38,600.00 excluding VAT, idempotent calculation, retained previous result and
edit invalidation. All declaration row contents/counts match the before-state;
the temporary insert may consume an auto-increment value. No business record was
retained. Browser evidence, migration and HTTP/MySQL results are retained in ignored
tmp/manual-declarations-2026-11-30. DEV and TEST staff routes require sign-in and
identify the same application version; the public Operations path returns 404.

Protected TEST backup/previous-release/manifest/configuration references:
`/var/lib/jelastic/vcs/smvs-operations-test/backups/manual-declarations-fdf8b9eda0fa`.
Previous application 49240206 is retained. For a code rollback retain additive
schema 0061 and all new declaration history; prefer forward repair after feature
use. Never restore stale business/authentication data or discard local_data to
force a downgrade. Production and production Connect were not updated. The
following documentation checkpoint changes no installed application files.

### CHG-045 authorised targeted PROD release — 2026-11-30

Owner explicitly requests manual self-declarations and the fee action in PROD.
Read-only preflight confirms installed source 1a6d2cb1, schema 0058, 612 retained
declarations and 85 invitation drafts. Verify the current 434-file runtime manifest.
The production candidate 7b15915 on release/prod-manual-declarations is based on
that installed source and backports only the qualified CHG-045 implementation,
its source/templates and regression/user documentation. All 656 candidate tests
pass locally. The public participant gateway and existing authentication/Hub
configuration are outside this targeted code update.

Migration 0058_manual_declarations branches from installed 0058 and adds only
local_data/version to declarations. It does not run 0059/0060 or revoke sessions.
Development migration 0061 is idempotent when these columns already exist; merge
0062 reconciles the targeted production and DEV/TEST migration paths. Migration
compatibility tests cover retained values and both application orders. Adding this
merge to development does not itself migrate DEV/TEST beyond installed 0061.

Require an affected-table SQL/source/configuration backup, unchanged old-column
CRM/authentication projections and original table counts, protected native test
results, short-lived source-bound TLS ALTER privileges removed afterwards, runtime
DML-only privileges and service/authentication verification. No Bexio invoice or
external email is part of release qualification. Executed results follow.

### CHG-045 executed targeted PROD checkpoint — 2026-11-30

PROD now runs release/prod-manual-declarations application 7b1591527f9ae23a2be121a594b4e6466aa87176,
based on installed 1a6d2cb1 plus only CHG-045. Schema is 0058_manual_declarations;
no 0059/0060 authentication/Hub migration or participant-gateway deployment occurred.
Future merge 0062 is prepared in development; DEV/TEST remain on their previously
installed schema 0061 until a subsequent authorised upgrade.

Qualification: 656 local candidate tests; 652 isolated hosted passes and four
known SQLite 3.34.1 downgrade exclusions. Verify 440 installed source/document
hashes, all 80 original table counts and 39 protected old-column fingerprints.
All 612 original declarations and 85 drafts remain; new columns initialise to
NULL/1. Runtime .env/Supervisor bytes and DML-only privileges are retained. Temporary
TLS migration identities, source-bound and limited to SELECT plus declaration ALTER
and Alembic-marker DML, were removed after both attempts.

A status-command exit code caused the first activation to restore the previous
source after the successful additive migration. Required services/data remained
available; the check was corrected to ignore intentionally stopped ancillary
services. The same qualified candidate was reactivated successfully. The original
and retry protected source/configuration/affected-table SQL backups remain under
`/var/lib/jelastic/vcs/smvs-operations-current/backups/manual-declarations-7b1591527f9a`
and its `-retry` sibling. Gzip was read-verified; no restore qualification is claimed.
Code rollback must retain additive schema/evidence and current production data.

Actual create-form rendering, staff-route sign-in enforcement and health checks
pass. All four required services run; duplicate portal/cleanup remain stopped.
A transient, unattached domain object verifies net CHF 38,600.00 without database
writes. No test declaration/customer, invoice, invitation or email was created
by acceptance checks. Public registration/participant entry remain available;
public staff creation is refused. Executed records are in the linked production
deployment document; private evidence is under ignored
`tmp/manual-declarations-production-2026-11-30`. Production branch documentation
checkpoint c99ce71 adds executed evidence without changing application files.

### CHG-045 correction — response to an existing imported invitation

Owner cannot create Sintetica's retrospective declaration because its MAH/year
already exists. Read-only PROD diagnosis identifies Sintetica SA data year 2025,
record 601, Selfdeclaration sent, with neither packs/sales group nor invoice
reference. The first release supported new records but not the pending-response
path. No customer values or record state were changed during diagnosis.

Add Actions → Record manual response for an assigned imported pending declaration
without submitted packs/sales group or invoice reference. Preserve immutable source
rows and record the response as a local overlay plus current packs/status/history.
MAH/year are locked. Keep imported base fee, including an explicit zero. Stale
versions, billed/completed records, identity changes and foreign Origin are refused.
Before billing, Edit manual response retains history and clears the current fee
calculation; original billing values remain separately visible. No automatic fee,
invoice or email is generated by saving a response.

Duplicate creation now returns an HTML review form with values retained. For one
pending invitation it offers explicit Save response to that record; other conflicts
show links for review. It never silently overwrites or chooses among duplicates.
This is source-only on existing PROD 0058_manual_declarations / DEV/TEST 0061.
Qualification and executed deployment results follow after verification.

Correction qualification: 44 relevant CRM/fee regressions pass in development and
in the targeted production branch. Added tests cover populated duplicate review,
explicit response save to the existing ID, fixed MAH/year, stale/foreign-Origin
and invoice guards, original staging preservation, separate fee calculation and
correction invalidation. Chrome verifies the complete pending-invitation flow at
1440/390/320 px with no overflow. No Sintetica values were entered or changed by
these checks; synthetic fixtures are used. Native/deployment checks follow.


### Executed pending-response correction — 2026-11-30

DEV/TEST application `60f8ba0d351f29f2567dce3e52cd796eabf58d3e` and targeted
PROD application `effb448601b882f56da2932ca7db00750da7d8a4` are installed.
The application changes match across branches; PROD retains its earlier independent
authentication/Hub baseline. This is a source-only release: schemas remain
0061_manual_declarations in TEST and 0058_manual_declarations in PROD.
All 44 relevant tests pass locally on both branches and natively on both servers.
TEST verifies 737 committed source hashes and preserves all 81 data-table
fingerprints and runtime configuration. All five TEST services run.
PROD verifies 440 source hashes, preserves all 36 protected CRM/portal/participant
table fingerprints and byte-identical environment/Supervisor configuration.
All four required services run and health returns 200; intentionally inactive
services remain stopped. Protected source/configuration backup:
`/var/lib/jelastic/vcs/smvs-operations-current/backups/declaration-response-effb448601b8-native`.
Read-only installed rendering verifies the response form for Sintetica SA 2025,
record 601, still awaiting a response; no customer values have been submitted.
HTTP authentication remains required; Connect's public staff response path is
404 and its home/participant login return 200. Runtime remains DML-only, with
612 declarations and 85 drafts retained. No invoice, external mail or business
record was created by qualification or acceptance. DEV portal health is 200.
This is technical pilot evidence, not a QMS-approved validation baseline.


### Owner scope clarification — declarations, accounting handover and validation (2026-11-30)

Operations collects/manages self-declarations and hands a CSV to accounting for
Bexio order import and subsequent invoicing. Invoice issuance/status/numbers and
Bexio invoice corrections are outside the Operations workflow. Supersede the
previously proposed invoice-correction package: allow auditable correction of all
declarations, including imported rows with legacy billing references; remove
invoice status/number from the active workflow while retaining original evidence.
Preserve explicit fee recalculation after edits. Correct internal MAH association,
MAH name and GLN are essential CSV handover acceptance criteria. Specify export
version traceability and corrected handover before implementing that package.
See docs/integration/self-declaration-workflow.md for the target boundary.

VerifyIt app work is deferred. The Sintetica discount/VAT/rounding calculation was
an ad hoc request, not a new invoicing feature. CHG-003 manipulation-resistance,
minimum five-year retention and restoration validation have explicit high owner
priority. No application, database, server or customer-data change accompanies
this requirements clarification; current deployed edit guards remain in place.


## 2026-11-30 — display package installed on PROD

Targeted application `4d800cef` now serves Alert explanation, grouped pack data,
country flags, permitted Location/PLU, fuller Original data and the shared footer
on Operations, Alert Desk and Connect. Schema/authentication/Hub policy remain
unchanged. Nginx config `b55b7cc0` allows the exact footer CSS route (development
counterpart `963c802`). 670 local / 666 hosted tests pass with four known SQLite
migration exclusions. Source/configuration/data preservation and actual HTTPS
version/footer/access checks pass. Deployment/rollback evidence:
[display package](../deployment/DISPLAY-PACKAGE-PRODUCTION-2026-11-30.md).


## Targeted PROD passkey onboarding — 2026-11-30

Owner authorises CHG-040 only after the display package. Returning participants
must use user-verified resident passkeys; email invitations plus mailbox code
create setup-only sessions (15 minutes). Passkey enrolment rotates to an eight-hour
participant session; ordinary key management requires proof within ten minutes.
Operations NMVO/admin staff can reissue setup or reset access with a documented
identity-check reason. Existing SendGrid sender/key/template remain unchanged.
No actual invitation is sent by deployment qualification.

Targeted PROD migration applies 0059_passkey_onboarding and joins it to the already
installed manual-declaration branch with 0063_merge_passkey_manual. It invalidates
old sessions, login tokens and legacy single-case capabilities, preserves passkeys
and records policy activation. Do not roll back to mailbox authentication or
restore old session proofs; keep participant access stopped for forward repair
if migration/activation fails. A protected affected-table SQL/source/configuration
backup, temporary source-bound TLS migration identity and verified cleanup are
required. Runtime privileges remain unchanged.

Hub closure and VerifyIt/scan entry are excluded. Main development adds no-op
0064_merge_production_passkey to reconcile its later Hub/manual graph; do not
upgrade PROD to development head. PROD's two existing access grants currently
have no passkeys; the operator must issue setup invitations after activation.
This records the authorised candidate; executed deployment evidence follows.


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
See [deployment evidence](../deployment/PASSKEY-ONBOARDING-PRODUCTION-2026-11-30.md),
including the recovered pre-migration attempt and forward-repair-only boundary.


### Passkey status clarification — 2026-11-30

Owner reports QR sign-in while Operations says Setup started. Read-only PROD
inspection confirms historical mailbox acceptance on 2026-11-28, expired
invitation and no active key/setup session for that MAH access. Historical
accepted_at must not imply current passkey setup progress. Display Passkey setup
required until a current scoped key exists; retain Passkey configured afterwards.
No authentication/session/data policy change or invitation delivery.


### Executed passkey status correction — 2026-11-30

PROD Operations installs source-only `c8ddbdd9817f29e62941a8856da1bd1605121193`;
development source is `7c47cc0`. 37 development and 36 targeted PROD regression
tests pass locally; the 36 production-branch cases also pass isolated on the host.
The difference is the intentionally excluded scan-entry case. 450 source hashes,
36 protected table fingerprints and runtime configuration bytes are verified.
Only the staff portal process is restarted; schema stays 0063_merge_passkey_manual,
participant gateway/authentication and existing sessions are unchanged. A read-only
check using the actual portal environment confirms Passkey setup required and no
registered passkey for the reported MAH access. No onboarding reset or email was
sent. Existing accepted_at/source dates remain untouched. Backup:
`/var/lib/jelastic/vcs/smvs-operations-current/backups/passkey-status-c8ddbdd9817f-native`.
Private results/scripts: ignored tmp/passkey-status-2026-11-30. This is technical
pilot evidence; TEST runtime is not redeployed by this PROD label correction.


## CHG-046 — Configurable automatic local A7 completion (2026-12-01)

Owner selects automatic operation for the A7 Export/Destroy business rule, with
optional operation-code criteria. A2/A3 remain manual; no regular AMS polling,
Hub writes/reopening handling or pack-state changes are included.

The fixed evidence core requires complete pack identity, consistent retained/raw
identifiers, matching reported/requested Exported or Destroyed state, identical
Location and market and an unambiguous timezone-bearing PLU before the alert.
Optional filters: Export/Destroy/both, market list, eight-digit operation-code
allowlist, maximum elapsed minutes and additional retained pack-audit evidence.
Missing, corrupt, contradictory or outside-scope evidence never matches.

Existing decisions, individual findings/analysis/follow-up/due dates, participant
findings and shared attachments are excluded. Unknown market responsibility is
excluded. Foreign-initiated cases record foreign_support_complete, never an AMS
closure. Each local completion retains original source hash, rule revision/version,
configuration/activating actor/reason and exact checked evidence in the existing
transactional review audit. GET preview is read-only. Reopened/changed previously
reviewed cases are not silently overwritten; cycles find later unreviewed records.

Admin-only same-origin configuration requires a reason, version and acknowledgement
that enabling applies to retained and future matching cases. Revisions are append-
only in the application. Existing manual scope changes preserve automatic settings.
Policy changes and bounded worker batches share a database lock. Each pass handles
at most 100 candidates; source/review locks and versioned saves prevent stale writes.
An inactive/missing/invalid policy performs no business writes. Deployment defaults
to inactive; activation uses the explicit saved configuration in the rule form.

Schema 0065_automatic_a7_rule adds nullable revision JSON and a progress table;
0065_prod_automatic_a7 supplies the same idempotent change directly after targeted
PROD 0063, avoiding Hub migrations. No-op 0066 reconciles the two paths in DEV/TEST.
No policy or existing review is backfilled. Downgrade refuses configuration loss.
The regular scheduler executes explicitly enabled local policies also in manual-
import mode. A separate DB-only TEST rules worker avoids coupling with Hub polling.

Qualification: 723 full-suite local tests pass. Targeted cases cover evidence
mismatches, time/code/market/operation filters, policy defaults/pause/versioning,
original evidence and actor audit, idempotency, old/new records, review protection,
attachments, participant findings, namespace/source revisions and both migration
paths. Chrome demonstrates save/enable, read-only page views, one local completion,
idempotent repeats and 1440/390/320 px layouts. Source is qualified before deployment.
This is technical pilot evidence; five-year/manipulation/restore validation remains
CHG-003. Executed migration/server acceptance will be recorded separately.


CHG-046 guard extension: current-source SMVS response requests and case/pack
instructions also exclude automatic completion, even before a participant has
answered. Two additional regression cases cover these active investigations.


CHG-046 executed in DEV, TEST and targeted PROD Operations; inactive in all three.
Final PROD source 0c3fa9e, schema 0065_prod_automatic_a7; DEV/TEST source d87e901,
schema 0066_merge_automatic_a7. Existing business data and runtime settings retained.
Read-only PROD default-filter preview: 17,879 eligible, 289 protected reviews.
[Executed deployment and qualification](../deployment/AUTOMATIC-A7-2026-12-01.md).

## CHG-047 — Typed exception-rule configurator (2026-12-01)

Owner approves the bounded generic configurator after reviewing the A7-specific
implementation. Implement in DEV/TEST first; PROD is a separate package decision.
Reuse Configure view interaction conventions, not positional column predicates.
Provide the explicitly catalogued original API fields and derived PLU-to-alert
minutes, typed constants/field comparisons, bounded AND/OR groups, and a streaming
read-only full-namespace preview with actual values/provenance and action guards.

Actions are restricted to marking To do or the existing fixed A7 Export/Destroy
completion profile. Arbitrary predicates cannot close A2/A3. Original evidence,
source namespaces, running investigations and existing decisions remain protected.
Multiple rules use independent append-only application configuration revisions,
row locks and bounded cursors. Workers run rules by ID per pass; existing marks/
decisions protect cases against subsequent actions, rather than promising global
priority semantics. No Hub, pack-state or notification change is included.

Migration 0067 creates exception_rules and exception_rule_revisions, preserving
legacy revision rows and existing review/event data. Each latest saved legacy
policy transfers once, retaining valid activation, constraints and audit profile;
corrupt policies transfer paused. Its generic successor suppresses legacy worker
ownership. Previously saved decisions are not rewritten. New drafts stay paused.
Downgrade refuses to discard saved rule history. Technical pilot qualification
and executed DEV/TEST migration results follow; CHG-003 validation remains open.

CHG-047 qualification: 763 full-suite tests pass; final targeted set after retiring
legacy writes and adding guarded-action cases: 78 passed. Migration/schema-to-model
comparison passes. Chrome verifies full-data preview without writes, explicit save/
activation, one synthetic completion, idempotency and 1440/390/320 px layouts. The
old automatic-settings POST is now read-only to prevent competing policy owners;
legacy execution remains only as a compatibility fallback where no migrated owner
exists. Runtime rollback must keep rule workers stopped if restoring old code:
old code cannot honour later generic pause/configuration decisions. Forward repair
is preferred once migrated ownership or new revisions exist.


CHG-047 executed in DEV/TEST: application ac2dc2f, schema 0067_exception_rules.
TEST hosted regressions: 113 passed; 45 fingerprints and all 82 original table
counts preserved. Real MySQL revision/decision/audit and idempotency probe passed
with all writes rolled back. Installed pages/source hashes/paused defaults verified.
No policies activated; PROD unchanged.
[Executed deployment evidence](../deployment/EXCEPTION-RULE-CONFIGURATOR-2026-12-01.md).

## CHG-048 — Local rule closing note and qualified PROD configurator (2026-12-01)

Owner requests a separate optional local Closing Note, qualified in DEV/TEST and
then targeted PROD deployment of the configurator including this note. Rule JSON
accepts up to 1,000 characters for completion only. Existing three-key snapshots
retain their exact shape and remain executable; no backfill or rewrite of prior
rule revisions/decisions. New completions copy the note into their resolution and
transactional review event. Configuration reason and technical finding remain
separate. Preview/RCA/audit render escaped text with line breaks; mark-for-review
rejects a closing note. Editing future rule versions does not alter past notes.

Targeted PROD migration 0067_prod_exception_rules follows 0065_prod_automatic_a7,
creating only the two generic rule tables and transferring any saved legacy policy.
DEV/TEST merge 0068 joins the identical paths without rewriting saved settings.
Existing source/status/authentication/configuration boundaries remain protected.

Deferred: AMS Hub writes must first undergo IQE qualification. Future scope includes
National/NMVO permissions, status-transition/archive checks, accepted reason codes,
customReason versus separate messages, limits, duplicate/timeout reconciliation,
Hub-confirmed success and audit. No Hub write endpoint or automatic write action
is added or called in this package. This is a backlog requirement, not qualification.


CHG-048 executed in DEV/TEST (d2a0abd, schema 0068) and targeted PROD Operations
(e3618f3, schema 0067_prod_exception_rules). 769 main/756 targeted local tests;
751 hosted PROD passed with five known platform exclusions; 119 TEST regressions.
Real MySQL note/revision/decision/audit/render/idempotency checks rolled back fully.
Data/configuration/runtime grants preserved; no rule activation or Hub write.
[Executed deployment evidence](../deployment/LOCAL-CLOSING-NOTE-PRODUCTION-2026-12-01.md).

## CHG-049 — Distinguish local completion from observed Hub closure (2026-12-01)

Owner confirms that local completion and Hub-confirmed closure must remain
separate while the local rule reduces retained work. Show local status plus an
independent Hub observation in list/detail/RCA/Hub-history and local audit scope.
Missing/failed Hub reads mean Not verified, never an assumed open/closed state.
Match historical/background evidence to alert ID, source revision and environment;
label timestamps/provenance and request a fresh check before later writes. Keep
existing local status filter semantics. Display does not make extra Hub requests:
only the previously explicit read path gains a lookup timestamp.

The optional closing note is already stored in versioned rule/decision/audit
snapshots. Add visible pending Hub-reason mapping and exact audit linkage; new
rule decisions add closure_target=local and hub_reason_mapping=not_reviewed
(evaluator v3). No backfill, Hub action, reason conversion or eligibility approval.
No schema, rule activation, cursor reset or policy change. Preserve active rule
configuration/progress across source-only DEV/TEST/targeted PROD deployment.
Qualification and executed acceptance follow; IQE Hub writes remain deferred.

CHG-049 pre-deployment qualification: 778 main and 765 targeted PROD full-suite
checks pass. Focused status/read-only Hub/local review/rule tests: 94 passed.
Chrome verifies independent local/Hub labels, retained note/mapping text, and
1440/390/320 px layouts without overflow. Source-only rollout follows; active
rule settings and cursor/counter state must compare equal while services are stopped.


CHG-049 executed in DEV/TEST 0795b34 and targeted PROD 12ff0d4. Schemas unchanged.
778 main / 765 targeted local / 760 hosted PROD checks pass (five platform cases
excluded); 94 hosted TEST checks pass. Source/configuration/rule progress/audit
preserved. Installed status panels verified read-only. Live PROD inventory has
zero saved/enabled rules, already inactive before deployment; owner must be told.
No Hub write or activation performed.
[Executed evidence](../deployment/COMPLETION-STATUS-2026-12-01.md).

## CHG-050 — Explicit Activity calendar reporting periods (2026-12-01)

Owner requests presentation-ready month, quarter, half-year and year reporting.
Preserve the default last 30 complete UTC days and explicit legacy date URLs.
Add a shared pure date resolver and period selector to Verification/IMT and
organisation activity. Display exact dates with metrics. Calendar comparisons use
the preceding actual calendar period, including unequal month lengths. Ongoing
periods end yesterday, are labelled and suppress full prior-period comparisons.
Import gaps remain gaps; no invented zero coverage or summed stock snapshots.
No schema/configuration/source import, authentication, Hub or rule-policy change.

Qualification: 791 main / 778 targeted PROD full-suite checks pass. 34 focused
Activity checks cover leap years, boundary defaults, all calendar periods, legacy
URLs, differing month lengths, ongoing periods, gaps and invalid/future ranges.
Chrome verifies form submission, hidden/disabled controls and 1440/390/320 px
layouts without document overflow. Source-only rollout and acceptance follow.

CHG-050 executed: DEV/TEST f07d12c, targeted PROD e4dc42d; schemas unchanged.
34 hosted TEST checks and 773 hosted PROD tests pass (five platform exclusions).
Source hashes, preserved data/configuration and read-only installed reporting
acceptance verified. PROD November confirms 5’426 transactions / 537 exceptions
with 30/30 days. Q3 and annual figures have historical gaps, visibly labelled.
[Executed evidence](../deployment/ACTIVITY-PERIODS-2026-12-01.md).

## CHG-051 — Compact reporting controls and consistent footer (2026-12-01)

Owner requests four display refinements. Activity Reporting period becomes a native,
keyboard-accessible details disclosure, closed initially with the selected period
and exact UTC dates still visible. The shared footer is fixed to the viewport
bottom, with reserved content space and the Operations sidebar offset. Responsive
navigation/headings/view controls wrap at narrow widths and enlarged text.

Locations displays CH, LIE, Active and Suspended for the full current published
snapshot before table filters. NMVS locations have no country field: use confirmed,
non-archived CRM End User links, maintained country first then retained imported
country, with explicit unknown-country count. Never infer country from IDs/postcodes.
Suspended includes exact NMVS Location Status values Suspended and Organisation
Suspended; keep Deleted and other records visible in the directory.

Exception pack context shows original Product Code / Scheme once. A distinct
Normalised GTIN14 remains visible when it differs; original source evidence and
SAI matching are unchanged. No schema/configuration, import, authorisation, rule
or Hub change. Source-only DEV/TEST and targeted Operations PROD rollout follows.

CHG-051 qualification: 793 main and 780 targeted PROD full-suite tests pass;
35 focused Activity/participant/exception tests pass. Chrome checks native keyboard
period disclosure, submission and 18 page/viewport/text-size combinations: Activity,
Locations and exception detail at 1440/390/320 px and 100/200% text. Fixed footer
remains visible, final content clears it and document does not overflow. Original
source evidence, normalised-code distinction, metric scope and source namespace
are preserved. PROD country preview: CH 37, LI 9, unknown 4; Active 38, Suspended 3.

CHG-051 executed: DEV/TEST d634ad9 and targeted PROD Operations e72ab47,
unchanged schemas. 35 hosted TEST / 775 hosted PROD tests pass (five known platform
exclusions). Source/data/configuration and the existing active rule progress
preserved. Installed read-only acceptance confirms new metrics/disclosure/code
presentation and unchanged 334/334-day annual data.
[Executed evidence](../deployment/UI-POLISH-2026-12-01.md).


## CHG-052 — Separate monthly EMVO OBP reference directory (2026-12-01)

Owner-approved current snapshots of CH PMD MAHs and OBP Portal MAHs. Reporting
month is supplied explicitly; the owner confirms November 2026 for the files
received on 2026-12-01. Three additive tables hold the latest report bytes and
parsed values, expiring previews and metadata-only import receipts. No CRM,
Alert contacts, account permissions, findings, rule configuration or Hub state
are modified. No automatic external messages or monthly import is enabled.

Imports provides a two-file Drop-Zone, bounded validation and source preview,
then explicit replacement confirmation. Previews expire after 30 minutes and
are bound to the importing administrator. Publication locks a dedicated import
mutex, checks all expected versions before any write and commits both reports
atomically. Older reporting months cannot replace newer reports; stale previews
must be recreated. Identical bytes/month do not increment the snapshot version.
Expired previews are removed by the existing scheduler; source contacts are
not copied into receipts. No monthly contact-history directory is created.

NMVO staff can inspect CH uploaders, EMVS MAH-to-OBP relationships and Portal
entries with separately labelled SPOC/assistant contacts and reporting months.
Only explicit OBP organisation IDs join the two reports. CP numbers are separate;
missing-ID Portal entries remain separate. Product links use the current NMVS
OBP ID. CRM MAH links require a unique current GLN through current SAI-matched
products, never a name comparison or a contact merge. Absence from a report is
not proof of inactivity; a PMD listing is not evidence of a batch/serial upload.

Original CSV bytes and hashes are retained unchanged for each current snapshot.
Two exact duplicate Portal rows are collapsed only in the directory projection.
All six multi-OBP EMVS MAH relationships remain represented. Lower environments
use synthetic reports only; owner-supplied contact files are restricted to PROD.
This technical checkpoint does not establish approved system validation or the
outstanding five-year retention/manipulation-resistance controls.

Qualification and deployment evidence: OBP-REPORTS-2026-12-01.md.


CHG-052 executed: DEV/TEST application 821ec18 on 0069_obp_reports and targeted
PROD Operations d5b73ab on 0069_prod_obp_reports. Native MySQL import/rollback,
additive migration preservation, hosted qualification, actual PROD rendering
and private/public HTTP gates pass. November originals are imported in PROD
only (100 CH OBPs / 161 EMVS MAH IDs / 414 Portal entries). CRM/identity tables,
the active A7 rule and runtime configuration are preserved; the migration
account is removed. See the deployment record for counts, limitations, source
hashes and rollback references. No Hub write or external message was sent.


## CHG-053 — OBP / product / SMVS agreement report (2026-12-01)

Owner requests a report under Reports to identify OBPs supplying product data
for Swiss MAHs without a signed agreement linked in CRM. Read-only current
product snapshot with OBP ID and EMVS MAH ID, current SAI holder/GLN and unique
non-archived CRM MAH. Classify groups as Signed agreement linked, No signed
agreement linked or Assignment to review. Missing IDs, absent SAI/GLN or
missing/ambiguous CRM identities cannot become a missing-contract finding.
No name matching, contact synchronisation, inherited parent-company coverage,
contract creation or underlying data changes.

Group by OBP / source EMVS MAH / Swiss SAI holder, offer a status filter/search
and open the associated products and linked agreement records. Show whether
the exact OBP/EMVS MAH pair occurs in the latest CH PMD report, with its month,
separately from the current product snapshot. No historical upload claim or
assertion of batch/serial uploads; source EMVS MAHs and Swiss holders can be
different entities. No signed CRM agreement is a review indication, not proof
that no contract exists elsewhere. Metrics count groups, not legal entities.

No migration or environment change. Qualification/deployment evidence:
OBP-CONTRACT-REPORT-2026-12-01.md.


CHG-053 executed: DEV/TEST 0504e277 and targeted PROD Operations 7c9903f5,
source only on unchanged 0069 schemas. Full suites: 808 main / 795 targeted
PROD locally; 790 hosted PROD + five previously qualified SQLite exclusions;
23 focused hosted TEST tests. Browser filters and nine layouts pass. Actual
PROD report rendering, product drill-down, source manifests and authentication
gates pass. Original data, CRM, active rule, progress and decisions are retained.
Report scope: current 5,773 product records / 291 assignment groups; missing
signed agreements and unresolved identity mappings remain distinct. See the
executed deployment record for rollback references and interpretation limits.


## CHG-054 — Filtered alert workload overview and clear local completion (2026-12-02)

Owner resumes alert work and observes that Retained alerts remains the total
even after local completion/filter changes. The previous tile intentionally
counted all retained source alerts; it was not a remaining-work counter.
Replace the primary overview with Matching alerts, Locally open and Locally
completed, all computed from the exact filtered SQL selection before pagination.
Include native controls, personal Configure view conditions and all matching
pages. Preserve the retained total separately as source-inventory context.
Unresolved timestamp notices/selection remain available. Metrics are refreshed
when the page/filter request is loaded; no new background polling is introduced.

Only a resolved review on the current source hash is completed. Missing,
non-resolved and stale reviews count as locally open. This does not infer any
Hub status. Native response/to-do all-date semantics and CSV batch sizes are
unchanged. Apply SQL view configuration once for both list and aggregate.

Replace Support completed locally / Completed locally in the shared completion
panel with Local processing completed. Preserve all stored decision bases,
foreign-support meaning, notes, audits, rule versions and Hub-authority boundaries.
No migration, rule/configuration change, source deletion, Hub call or email.
IQE qualification and later Hub eligibility/reason mapping remain pending.

Qualification and source-only deployment evidence: ALERT-OVERVIEW-2026-12-02.md.


CHG-054 executed: DEV/TEST f7f28bf0 and targeted PROD Operations 78ad62ff on
unchanged schemas. Full local suites 811/798 and 80 focused tests on each
host pass. SQL/saved-view/pagination/response scopes, 12 browser layouts, native
MySQL totals, actual PROD rendering and authentication gates pass. All stored
source data, rule configuration/cursor, decisions and Closing Notes are retained.
Owner confirms the three current-selection metrics. Full inventory acceptance:
23,203 matching / 5,073 locally open / 18,130 locally completed. See executed
deployment record for source/rollback references, evidence and remaining Hub
IQE/reason-mapping/validation boundaries.


## CHG-055 — Generic rule actions and deterministic conflicts (2026-12-03)

Owner rejects type-specific actions. Implement Complete locally / Mark for
manual review; Hub closure unavailable pending IQE. Existing A7 configuration
is assigned to local completion with preserved evidence conditions and audited
revision, progress, note and old decisions. First executable rule in ID order
wins even across different cursor positions; namespace/record locks and atomic
audit prevent competing workers from overwriting decisions. Preview shows
precedence. No schema migration, Hub call or automatic A54 activation.
See GENERIC-RULE-ACTIONS-2026-12-03.md.


CHG-055 executed: DEV/TEST 5d67b534, targeted PROD cb9f8a1b, schemas unchanged.
827/814 full local and 120/119 isolated hosted tests pass, with browser and
rolled-back TEST MySQL precedence checks. Source/configuration/data preserved.
PROD A7 rule 1 is explicitly assigned to Complete locally in audited version 2;
old revision, note, filters, progress and decisions retained. A54 eligibility
verified read-only; no A54 rule activated. Hub writes remain unavailable.
See executed GENERIC-RULE-ACTIONS-2026-12-03.md for evidence/rollback scope.


## CHG-056 — Generic Rules workspace and historical decision criteria (2026-12-04)

Implement the approved overview/configuration proposal with Save changes, optional
Change note and hidden technical rule versions. Keep internal audit revisions and
optimistic guards. Add explicit, audited execution order with cross-cursor conflict
protection; existing policies default to unchanged ID order. Keep case-level applied
criteria, observed/comparison values, action and note as immutable evidence. Remove
legacy controls from the normal workflow; retain read-only history. No migration,
policy activation/reordering, Hub write or email during deployment.
See RULES-WORKSPACE-2026-12-04.md.


CHG-056 executed: final DEV/TEST 54c22f9e, targeted PROD 1e7d9997. Workspace
full local 842/829 and hosted 167/166 tests pass; historical-label follow-up
41 local and 19/19 hosted checks pass. Responsive browser and rolled-back
MySQL order/conflict checks pass. Schemas, source data, historical decisions,
policy configuration/activation and original order are preserved. No migration
or Hub write. See executed RULES-WORKSPACE-2026-12-04.md for evidence/rollback.


## CHG-057 — Restore Conditions after cached older editor code (2026-12-04)

Reproduce incompatible cached script on the new Rules form. Content-hashed
script URLs, independent condition initialisation and visible guarded failure
restore editing. Browser regression warms old code, enters A54/EU and preserves
name/Closing Note through read-only preview. No rule/configuration/schema change
or Hub call. See RULE-EDITOR-CACHE-2026-12-04.md.


CHG-057 executed: DEV/TEST 83e7e9fb, targeted PROD ff6a2213. 68 local and
68/68 isolated hosted checks pass. Cached older script failure reproduced and
fixed new A54/EU form verified in Chrome. Public PROD asset matches its rendered
content revision. Configuration, source data, rules and historical decisions
are preserved. See executed RULE-EDITOR-CACHE-2026-12-04.md.


## CHG-058 — Retire additional Pack Audit rule requirement (2026-12-04)

Owner requested removal of the switch and associated eligibility logic.
Exception/PLU predicates, manual investigation, precedence and protected work
remain. Historical snapshots are retained; legacy flags are inert. New decisions
record effective settings separately from retained historical configuration.
No schema or policy data migration, activation, Hub write or email is included.
See REMOVE-RULE-AUDIT-2026-12-04.md.


CHG-058 executed: DEV/TEST 5e32a9ed, targeted PROD
29a43a43. Full suites 855/842; hosted regressions 128/127.
Switch and automatic report requirement removed; manual Pack Audit retained.
Schemas, current policy state and historical evidence preserved. See executed
REMOVE-RULE-AUDIT-2026-12-04.md for preservation and rollback evidence.


## CHG-059 — Fast bounded exception-rule catch-up (2026-12-04)

Owner authorises controlled scheduler stop, performance improvement and restart.
Conservative positive mapped-field SQL prefilter for local completion only;
unsupported operators/OR branches fall back to broader selection. Full original
source/retained consistency and existing work/precedence checks remain under lock.
New/recent observations get a bounded lane; backlog commits between batches.
Eight-second/32-batch pass budget and oldest-served scheduling prevent monopoly.
No policy activation/reordering, schema migration, Hub writes or notifications.
See RULE-PERFORMANCE-2026-12-04.md.


CHG-059 executed: DEV/TEST 9fd7b255, PROD cada437e.
Full suites 861/848; hosted 156/155 and rolled-back native MySQL checks pass.
Scheduler restarted; data/configuration preserved at installation. Enabled-policy
catch-up observed: A52 967 locally completed.
See executed RULE-PERFORMANCE-2026-12-04.md for qualification/rollback evidence.
