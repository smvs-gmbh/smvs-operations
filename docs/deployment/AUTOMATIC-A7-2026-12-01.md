# Configurable automatic local A7 rule — executed deployment, 2026-12-01

Technical pilot evidence for CHG-046; this is not an approved validation baseline.

## Scope and release boundary

The owner selected automatic local completion for A7 Export/Destroy. Operators
can filter operations, source markets, eight-digit Operation Codes, maximum
PLU-to-alert interval and additional retained Pack Audit Trail evidence. Fixed
pack/state/Location/market/time consistency checks cannot be disabled. Existing
reviews, participant findings, attachments, SMVS requests and instructions are
protected. A2/A3 remain manual. Foreign cases complete SMVS support only.
No AMS Hub calls, Hub status writes, pack-state changes or email sends are added.

Installation leaves the rule inactive. An administrator must save a reason and
explicit acknowledgement covering retained and future cases before enabling it
at /intelligence/rules. Every completion retains the exact evidence and rule
revision with its review audit. Suspending the rule stops later batches; it does
not reverse previous decisions. Once configuration/decisions exist, use forward
repair, not schema downgrade or business-data restoration.

## Qualified and installed versions

| Environment | Application commit | Schema | Execution |
|---|---|---|---|
| DEV | d87e901d59dc4ea4142d820bb15f8b2241278ce3 | 0066_merge_automatic_a7 | Local portal restarted; standalone local worker running |
| TEST | d87e901d59dc4ea4142d820bb15f8b2241278ce3 | 0066_merge_automatic_a7 | Six supervised services running, including DB-only rules worker |
| PROD Operations | 0c3fa9ec7aefd09837eb57fad694b92faba5a57f | 0065_prod_automatic_a7 | Existing scheduler, portal, API and mail running |

PROD uses the targeted branch, excludes the development Hub-sync migration/module,
and preserves public gateway, runtime secrets, service configuration and access
controls. DEV/TEST and PROD intentionally have different Git commits because PROD
contains only qualified packages. Documentation checkpoints do not change the
installed application versions above.

## Verification and data preservation

- Main full suite: 723 passed before the final worker-isolation and investigation
  guards; final targeted suite: 73 passed. PROD initial full suite: 711 passed;
  final targeted suite: 72 passed. Final PROD-hosted suite: 708 passed, five known
  SQLite-platform migration cases deselected (listed in private qualification).
- TEST final hosted regression set: 74 passed. Actual MySQL positive probe saved
  decision and audit atomically, repeated without duplication; all probe writes
  rolled back. An initial fixture omitted explicit flush with autoflush disabled;
  the corrected fixture passed. No persistent enabled policy was created.
- Chrome: save/enable, read-only GET, exactly one synthetic local completion,
  idempotent repeat, 1440/390/320 px layouts with no horizontal overflow.
- DEV: six protected table fingerprints preserved. TEST: 42 protected fingerprints
  and 81 original table counts preserved through migration; final source-only
  guard update preserved all 82 table fingerprints. Private runtime unchanged.
- PROD: 42 protected table fingerprints and all 80 original table counts preserved.
  No existing review changed; all automatic configurations remain NULL and progress
  table empty. Health 200; all four intended services running. Temporary TLS,
  source-bound migration identity removed; runtime privileges unchanged.
- Read-only installed PROD page render shows the rule, optional Operation Codes,
  reason and Disabled status. All 453 installed source hashes match. Public login
  returns 200; public /intelligence/rules returns 404. Staff authentication retained.
- A local worker launch initially resolved the venv executable symlink and therefore
  used system Python without dependencies. Relaunch using the venv path succeeded;
  no database work occurred in the failed process.

No production authentication test used a real user's credentials or sent an email.
Formal manipulation-resistance, five-year retention and recovery qualification
remain pending under CHG-003.

## Read-only PROD preview

For both operations, all confirmed markets, no code/time filter and no additional
Pack Audit Trail requirement: 18,168 candidates scanned, 17,879 eligible and 289
excluded due to existing reviews. Eligible: 17,829 foreign-support completions and
50 CH/local completions. These are a snapshot, not completed decisions; no writes
or external calls occurred. Narrower saved filters reduce the eligible set.

## Backup and rollback evidence

PROD source/configuration and rule/schema SQL backup:
`/var/lib/jelastic/vcs/smvs-operations-current/backups/automatic-a7-0c3fa9ec7aef`.
SQL SHA-256: `d22b6bce6125f14d000917f7fa78e7dd7cf07ddb19c0d52d1d81945e84c41f5a`.
TEST migration backup: `.../backups/automatic-a7-5420bbc1cd02`;
final source backup: `.../backups/automatic-a7-guards-d87e901d59dc`.
DEV SQL SHA-256: `deb561bbe46b82e69edd7a7d699a7ef9c25016d76d255712554b3b553d555598`.

Owner-only ignored evidence folder: tmp/automatic-a7-2026-12-01, including
staged-tests.json, dev-migration.json, test-deployment.json,
test-guards-deployment.json, test-mysql-verification.json, production-preview.json,
production-deployment.json, production-acceptance.json and migration-account-cleanup.json.
Private runtime configuration, database backups and credentials are not in Git.

Before activation, the inactive additive schema can remain while previous source
is restored. Deployment recovery must preserve any configuration/review created
after activation. Never restore business rows just to undo an application release.
