# Separate monthly EMVO OBP reference reports — 2026-12-01

Technical owner-operated pilot checkpoint for CHG-052; not an approved QMS
validation baseline. Owner approved separate reference imports and confirmed
November 2026 as the reporting month. CRM and Alert contacts remain unchanged.

## Scope and qualification

Three additive tables and the reference:obp_reports import mutex. Main schema
0069_obp_reports follows 0068_merge_exception_rules; the targeted PROD branch
uses 0069_prod_obp_reports after 0067_prod_exception_rules. No Hub writes, rule
activation, bulk closure, VerifyIt rollout or contact/account synchronisation.

Main full suite: 801 passing before the final additional relationship-provenance
test; the final eight OBP portal/service tests pass, including that test.
Targeted PROD branch full suite: 789 passing.
Dedicated migration tests exercise additive preservation and refusal to discard
retained report evidence. Browser QA verifies drop and native file selection,
preview, explicit confirmation, source-labelled contacts and all four views at
1440, 390 and 320 px without horizontal overflow. Synthetic fixtures only.
Evidence retained under ignored tmp/obp-implementation-2026-12-01.

Reports are bounded to two files/2 MiB each, 10,000 rows, 40 columns and 4,096
characters per cell. UTF-8/BOM, comma and semicolon are supported. The exact
original bytes/hash are retained; numeric identifiers are never coerced to
floats. Publishing serialises on the dedicated mutex and compares both versions
before any write. Import role, origin, ownership, expiry, stale previews,
replay, malformed input, duplicate rows, CP isolation, escaping, current product
provenance and ambiguous/missing CRM GLNs are covered.

## Initial original reports — PROD only

- CH report SHA-256:
  0e43abd5ba2a420196dc21237696e3ba365f1da445580cc83a9141c80c7ebaae
- Portal report SHA-256:
  a62f40d583b6272e75f468608aeb7ac252e4489d20c0973e3fa280152fb748db
- Expected: 167 CH relationships, 161 EMVS MAH IDs, 100 CH OBP IDs;
  904 Portal source rows / 902 effective rows, 414 CP numbers.
- Six EMVS MAH IDs have two OBPs. 41 Portal rows lack an organisation ID.
  23 CH OBP IDs also occur in the Portal report. These are not failures.

## Deployment and recovery boundary

Before activation, verify source manifests, preserve service configuration,
back up metadata and compare existing protected-table fingerprints and table
counts while services are stopped. The only expected existing-table changes
are the Alembic revision and one new import-mutex row. Preserve the active A7
rule, decisions and cursor. Use a temporary source-bound TLS migration account
on PROD; remove it after migration and leave runtime DML rights unchanged.

Source rollback may retain the additive tables and mutex. Never downgrade
populated report evidence or restore stale CRM/authentication/rule data. If
activation fails after migration, prefer forward repair or the previous source
on the additive schema. Original contact files are not sent to lower systems.

Executed deployment receipts will be appended after activation.


## Executed checkpoint

| Environment | Application | Schema | Verification |
| --- | --- | --- | --- |
| DEV | 821ec18fc303a618bf436d314e0dcb270664c211 | 0069_obp_reports | 84 original table counts / 41 protected fingerprints preserved; native MySQL import and rollback pass |
| TEST | 821ec18fc303a618bf436d314e0dcb270664c211 | 0069_obp_reports | 788 source files verified; 11 hosted focused tests; 84 original table counts / 47 protected fingerprints preserved; native MySQL import and rollback pass |
| PROD Operations | d5b73ab61c8c0242e4efef5ec10d0400725bd63e | 0069_prod_obp_reports | 789 full-suite tests locally; 784 hosted tests + five pre-existing SQLite 3.34 platform exclusions; 477 source files / 83 original table counts / 45 protected fingerprints verified |

The five hosted exclusions are the pre-existing migration cases named in the
retained qualification receipt (the artifact-content test has two parameters).
They pass in the local 789-test suite. The dedicated OBP migration and all OBP
service/portal tests also pass on the hosted runtime. No production database
access occurs during isolated hosted qualification.

All environments preserve runtime configuration. Four intended PROD services
and all six TEST services are running; the two intentionally stopped PROD
services remain stopped. The temporary source-bound TLS migration account was
removed; runtime privileges are unchanged. The existing active A7 rule, source
configuration, cursor, reviews and decisions survived the stopped-service
transition unchanged. Subsequent worker operation continues normally.

The two original November reports were imported in PROD through the same
preview/atomic-publish service, under the explicit maintenance attribution
maintenance:owner-request-2026-12-01, without impersonating a portal user.
Counts match the initial source analysis: 100 CH OBP IDs, 161 EMVS MAH IDs,
414 Portal entries, 23 cross-report OBP IDs and six multi-OBP MAH identities.
The current snapshots have version 1, one metadata-only import receipt exists
and no import previews remain. Before/after fingerprints match for 41 CRM and
identity tables. No original contacts were loaded into DEV or TEST. Native
qualification used synthetic files in a savepoint-backed outer transaction,
then verified that the complete import/receipt/draft changes rolled back.

Read-only rendering against the actual PROD database confirms CH/Portal/MAH
row counts 100/414/161, the contact detail and import templates, current product
OBP IDs and three native GLN-based MAH queries. No account/session is created
for this internal rendering check; it is not a claim of a new end-to-end
interactive passkey test. HTTP checks verify nine unauthenticated staff-route
redirects across DEV/TEST/PROD, four public Connect/TEST route refusals and all
three expected login footer source versions. The separate PROD Connect
deployment is unchanged. The disposable local browser fixture was stopped.

Recovery references:

- DEV ignored evidence: tmp/obp-implementation-2026-12-01/dev-backup.
- TEST: /var/lib/jelastic/vcs/smvs-operations-test/backups/obp-reports-821ec18fc303;
  previous release d634ad9a74612344a272a091ce8b22df4dede92a.
- PROD: /var/lib/jelastic/vcs/smvs-operations-current/backups/obp-reports-d5b73ab61c8c;
  previous source e72ab479db2e63d01a6f37a4f21d5c22bd37e67b.

Source rollback can retain the additive schema. Preserve the current original
reports and import receipt; do not downgrade populated tables or restore old
authentication, CRM or rule state. This documentation-only checkpoint does not
change the deployed application commits above.
