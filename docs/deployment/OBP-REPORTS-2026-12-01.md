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
