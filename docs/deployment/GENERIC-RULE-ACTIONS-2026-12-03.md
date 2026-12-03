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


## Executed qualification and deployment

DEV/TEST application: `5d67b534562c44d4ccc27c7b294719f668f443d3`. Targeted PROD Operations:
`cb9f8a1b8d4edc1bad257de4ff8033a4648da0db`. Development and production branches are separately
committed/pushed; no later authentication or Hub-sync package is brought into
PROD. Schemas remain 0069_obp_reports (DEV/TEST) and 0069_prod_obp_reports (PROD).

Full local suites: 827 (development) / 814 (targeted production). Final targeted
regression pass: 100. Hosted isolated suites: 120 TEST / 119 PROD staging, with
no exclusions or production DB access in pytest. Ruff and diff checks pass.
Chrome verifies generic selection, required note, review-note disabling, read-only
A54 preview and 1440/390/320 px layouts. A rolled-back TEST MySQL transaction
verifies cross-cursor precedence, a review winning over completion, one audit
event and no persistent synthetic record/rule.

TEST installation verifies 797 source files, all 87 table fingerprints
and unchanged runtime configuration. PROD installation verifies 480 source
files, 48 protected table fingerprints, all 86 table counts and configuration
unchanged before the separate policy assignment. Intended services are running
and health is 200. Connect remains isolated; staff routes require authentication.
DEV and PROD HTTP versions/gates pass. TEST version/gate is verified over its
private listener; the owner's local 8025 SSH tunnel was not running at this check.

Explicit A7 assignment converts PROD rule 1 from version 1 to version 2, still
enabled, action complete_local. Conditions plus the former evidence profile,
Closing Note and cursor/counters are preserved. The old revision and every
existing review/audit event remain unchanged; exactly one configuration revision
is added. No saved policies required conversion in DEV or TEST.

PROD renders the generic options, disabled Hub option and visible rule-ID
priority. The reported CH-NCP-CXG-AR7-28H-E3P is eligible for the generic local
action in a read-only assessment; no A54 policy or completion was created.
No Hub closure request, pack-state update or external email was sent.

Source backups:
- TEST: `/var/lib/jelastic/vcs/smvs-operations-test/backups/generic-actions-5d67b534562c`
- PROD: `/var/lib/jelastic/vcs/smvs-operations-current/backups/generic-actions-cb9f8a1b8d4e`
- Original PROD rule/revision backup: `/var/lib/jelastic/vcs/smvs-operations-current/backups/generic-actions-policy-20261203T203205Z`

Deployment evidence is retained in the ignored technical workspace and private
server backup locations. Follow the policy-aware rollback instructions above.
Manipulation-resistance, five-year retention and recovery validation remain
separate; this checkpoint is not a QMS approval.
