# Rules workspace and retained decision criteria — 2026-12-04

CHG-056 technical pilot checkpoint, not approved QMS validation.

Owner approves the generic Rules overview/editor proposal, optional change notes
and hidden technical rule revisions. The normal UI exposes Save changes, not a
version management workflow. Immutable internal revisions, optimistic concurrency
and existing decision records are preserved. No schema migration is needed.

The Rules landing page redirects to the current list. Obsolete operation catalogue
and A7 configuration controls are removed from the normal workflow. Historical
settings are read-only in History; previously requested historical previews remain
read-only. Editor uses Conditions/Action/Closing note, contextual preview/history
and an explicit activation/apply confirmation instead of two checkboxes. Pausing
does not apply unsaved form edits. Hub closure remains unavailable.

Execution order is optional JSON metadata, defaulting to rule ID for all existing
policies. Reordering requires the complete current ID/state list, locks namespace
and rules, appends audited revisions and preserves conditions, notes, activation,
counters/cursors and decisions. Worker and preview compare (execution_order, ID)
so equal keys are deterministic. A prior executable review still blocks completion
even across different cursors. No existing policy is reordered by deployment.

New decisions retain the rule name, execution time/order, author of the applied
configuration, full predicate tree, actual values and comparison-field values,
action, note, source hash and supporting repeat evidence. Evaluator 5. Root cause
analysis and Audit trail show the recorded criteria rather than current settings.
Historical decisions are not backfilled; absent comparison values are labelled as
not retained. Internal revision/evaluator metadata remains available in the audit
record. Source values, existing Closing Notes and prior decisions are unchanged.

No Hub write, external email, automatic policy activation, source rewrite or
configuration migration. Commit tested source before installation. Source/config
backups and data fingerprints must be checked. Rollback to the previous source
requires pausing or converting policies if the owner has already saved new order
metadata; never rewrite old revisions or case evidence. Five-year retention,
manipulation resistance and restoration validation remain separate.

Executed evidence follows; ignored workspace tmp/rules-workspace-2026-12-04.


## Executed qualification and deployment

Final DEV/TEST source `54c22f9e48e3913167955333a554bba5a0ec28b3`; final targeted PROD Operations
source `1e7d9997869f97be025af9de0c94ff29f10e726b`. Main workspace implementation was qualified
from 254be236 / dde55601. The final follow-up only corrects display of historical
closures whose retained configuration does not contain the newer action field:
a retained closure timestamp establishes local completion; an unknown action
without outcome evidence is labelled Action not retained, never invented.
Historical review/source/audit data is not rewritten.

Full local suites for the workspace: 842 development / 829 targeted production.
Hosted isolated workspace regressions: 167 TEST / 166 PROD staging. Historical
label correction: 41 relevant local checks and 19 hosted checks on each server.
No hosted test deselections or production DB access in pytest. Ruff/diff checks
pass. Chrome checks order save, optional note, radio/note visibility, invalidated
preview after edits, explicit activation/pause and six desktop/mobile layouts
(1440/390/320 px). A rolled-back TEST MySQL transaction verifies changed priority
across cursors, review precedence, one audit event and complete fixture rollback.

Final TEST installation verifies 801 source files and all 87 table
fingerprints. Final PROD installation verifies 482 source files, 48
protected table fingerprints and all 86 table counts. Runtime configuration and
schemas are unchanged (0069_obp_reports / 0069_prod_obp_reports). Intended services
are running; health is 200. Source and rollback backups exist for both stages:
- TEST final: `/var/lib/jelastic/vcs/smvs-operations-test/backups/rules-workspace-54c22f9e48e3`
- PROD final: `/var/lib/jelastic/vcs/smvs-operations-current/backups/rules-workspace-1e7d9997869f`
- Initial workspace deployment backups are recorded in the technical workspace.

PROD read-only rendering verifies the current Rules list/editor, old landing
redirect, optional Change note, absence of visible rule-version controls and
Recorded rule decision in Root cause analysis and Audit trail. Existing policy
1 remains active at its original technical state with its exact configuration,
Closing Note and initial ID-based position. No rule was reordered or activated
by deployment; all past reviews and audit entries remain intact. Staff gates
and DEV/TEST/PROD versions pass; Connect denies these private routes. No Hub
closure, external email, migration or original-data rewrite was performed.

New decisions retain comparison values; old decisions without them are not
backfilled. Technical history remains internal. The field Configuration reason
is replaced with an optional Change note, not erased from historic records.
Five-year retention, manipulation resistance and recovery validation are still
separate QMS work; this technical checkpoint is not validation approval.
