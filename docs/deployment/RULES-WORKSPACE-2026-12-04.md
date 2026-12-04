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
