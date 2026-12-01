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


## Executed checkpoint

- DEV and TEST application: 0504e2774e1e11e65326ed48984a8fb23977e577.
  Schema remains 0069_obp_reports. DEV authenticated portal restarted with its
  preserved private environment. TEST verifies 793 archive files, 23 focused
  hosted tests and identical fingerprints for all 87 tables while services
  are stopped. Its runtime configuration is byte-identical and six services
  are running.
- Targeted PROD Operations: 7c9903f5af3f8c7cf3f16ebfab2910c52957d260.
  Schema remains 0069_prod_obp_reports. 795 local full-suite tests pass;
  790 hosted tests pass with five existing SQLite 3.34 migration-platform
  cases excluded (all five pass locally). Qualification does not access the
  production database. 480 source files, all 86 original table counts and
  48 protected table fingerprints are verified. These include the three OBP
  report tables as well as CRM, identity, rule, cursor and review evidence.
  Four intended services run; the two intentionally stopped services remain
  stopped. Runtime configuration and active A7 policy are preserved. No
  migration account or privilege change is needed.

Read-only native PROD qualification and actual post-deployment template rendering
confirm 5,773 current product records in 291 assignment groups: 110 with a signed
linked agreement, 14 without one, and 167 requiring identity/source review.
The 14 groups cover seven distinct CRM MAHs and 598 product records. This is
the current product inventory, broader than the November PMD-listed subset.
The report explicitly distinguishes the monthly exact-pair listing. A native
report build took about 1.9 seconds; this is technical evidence, not a load SLA.

Post-deployment summary/filter/product drill-down rendering against actual
PROD data passes. No account/session or business record is created by this
internal rendering check; it is not a new interactive passkey test. Actual
HTTP requests verify staff authentication redirects on DEV/TEST/PROD, refusal
on the public Connect/TEST hosts and all three expected source versions in
the login footer. No public Connect deployment, external email or Hub call
was made. November originals and the existing import receipt remain in place.
The disposable local browser fixture was stopped.

Rollback references:

- TEST: /var/lib/jelastic/vcs/smvs-operations-test/backups/obp-contract-report-0504e2774e1e;
  previous release 821ec18fc303a618bf436d314e0dcb270664c211.
- PROD: /var/lib/jelastic/vcs/smvs-operations-current/backups/obp-contract-report-7c9903f5af3f;
  previous source d5b73ab61c8c0242e4efef5ec10d0400725bd63e.

Restore source/manifest references and restart intended services only; retain
current database state. No schema downgrade or stale business/authentication
restore is appropriate. This documentation-only follow-up does not alter the
deployed application commits. Outstanding system-wide retention and manipulation
resistance validation remains outside this technical checkpoint.
