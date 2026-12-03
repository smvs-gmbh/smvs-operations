# Generic exception-rule actions — 2026-12-03

CHG-055 technical pilot checkpoint, not approved QMS validation. The stopped
uncommitted A54-specific experiment was not deployed. It is replaced by
complete_local and mark_for_review, independent of alert type. Close in AMS Hub
is visibly unavailable pending IQE qualification; server submissions are rejected.
No Hub call, pack-state change or email is introduced. Generic local completion
requires a Closing Note, protects investigations and decisions, and checks
consistency of mapped/original fields. No A54 policy is created or enabled.

Conflict policy: ascending rule ID, first matching executable rule wins.
A later worker checks earlier enabled, correctly versioned rules regardless of
their cursors, and defers to them. Namespace locking serialises workers and
configuration changes; record locks protect decisions and audit transactions.
A prior review mark blocks completion. Paused/nonmatching/ineligible rules do
not block. Existing decisions are not replaced after policy edits/activation.
UI preview accounts for earlier rules and explains deferral. Resolution evidence
includes the winning rule/revision and precedence strategy.

A7 assignment: explicit idempotent conversion creates a new audited revision,
changes the action to complete_local and adds verifiedRepeatEvidence = true as
a condition. This derived condition preserves the former full A7 evidence
contract, including pack identity, consistent operation/state, same Location
and market, PLU timing and confirmed responsibility. Existing filters, Closing
Note, enabled state, counters/cursor and old revisions/decisions are retained.
Policies without a Closing Note retain backend compatibility until the owner
provides a note; no note is fabricated. Runtime compatibility permits the old
action only for retained configurations, not as a UI choice. No schema change.

Rollback: previous source/manifest. After policy conversion, first restore its
previous action/conditions through a new audited revision (preserving history),
or pause generic policies before reverting to an incompatible source. Retain
private configuration/data backups. Hosted source and data-preservation checks
precede the separate, audited policy conversion.

Execution evidence follows. Ignored workspace: tmp/generic-actions-2026-12-03.
