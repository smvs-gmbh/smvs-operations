# OBP / product / SMVS agreement report — 2026-12-01

Technical owner-operated pilot checkpoint for CHG-053, not an approved QMS
validation baseline. Read-only report under Reports → OBP & SMVS agreements.
No migration, configuration change, external messages or Hub writes.

Current observed product records are restricted to the published source
namespace and mapping run. The source OBP ID / EMVS MAH ID are retained;
Swiss names and GLNs come exclusively from a unique current SAI match.
Exactly one non-archived CRM MAH with this GLN is required. Only explicitly
linked agreements with status Signed count. Missing source IDs, SAI/GLN or
missing/ambiguous CRM MAHs are review cases, never proof of a missing contract.
Parent coverage is not inherited; source MAH and Swiss holder may differ.

Each row is an OBP / EMVS MAH / SAI-holder assignment group, not a legal-entity
count. Drill-down lists its current products and explicitly linked agreements.
The monthly CH PMD pair is source evidence only; absence does not prove
inactivity. Source/SAI/CRM values are not changed or reconciled by the report.

Qualification includes six targeted report regressions for source provenance,
role boundary, filter/detail selection, archived/ambiguous GLNs, missing SAI
without source-name fallbacks, missing source IDs, PMD pair evidence and
non-inherited parent coverage. Browser verification covers summary, filtered
report and product drill-down at 1440/390/320 px. Shared personal view and CSV
actions are reused. Full-suite and executed deployment receipts follow below.

Evidence is retained under ignored tmp/obp-contract-report-2026-12-01.
A source-only rollback restores the preceding source release/manifest, keeps
current database state and restarts the intended services. Preserve the
November original snapshots and existing active A7 rule, cursor and decisions.


Local qualification: 808 full-suite tests pass on main, 795 on the targeted
PROD branch. Ruff passes for the new Python modules/tests. Chrome verifies
that Configure view exposes the SMVS agreement scope and Apply retains it in
the server request; the product drill-down and nine responsive layouts pass.
Only synthetic fixtures are used for browser/tests.
