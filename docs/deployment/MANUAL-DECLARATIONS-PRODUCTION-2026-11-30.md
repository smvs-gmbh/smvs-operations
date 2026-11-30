# Targeted production manual self-declarations — 2026-11-30

Owner authorises manual declaration entry and the explicit annual-fee action on
PROD. Candidate is based on the installed production source 1a6d2cb1, with only
CHG-045 domain/model/routes/templates and its regression/user documentation.
Production Alert Desk/Connect registration, passkeys, email policy and Hub workers
remain on their installed code/configuration. No participant gateway deployment.

Target migration 0058_manual_declarations branches directly from installed 0058.
It adds only nullable local_data and version=1 to crm_self_declarations. Existing
source values remain unchanged. Unlike the full DEV/TEST upgrade this does not
run migrations 0059/0060 or revoke participant sessions. Future development
migration 0061 is idempotent over these columns; merge 0062 reconciles both lines.

Before activation verify the current source manifest/configuration, retain source
and affected-table backups, and compare pre-existing CRM/authentication values.
Use a short-lived, source-host-bound TLS migration identity and remove it after
use. Keep production runtime DML-only. Do not issue invoices or external email,
seed customers, run uncontrolled acquisition or expose private staff routes.

Smoke verification must cover staff authentication, create-form/detail rendering,
fee action/validation, preserved original billing data, service health and exact
source hashes. Any database write test must roll back fully. The feature computes
and retains net annual CHF fees only; it does not create Bexio invoices.
Executed candidate/tests/deployment results are recorded after verification.

Candidate qualification: all 656 tests of the targeted production branch pass
locally, including the complete migration-chain/schema comparison, manual entry,
CSRF/stale-version/duplicate guards, calculation snapshots, edit invalidation and
historical-source preservation. The candidate intentionally excludes every
unrelated post-production application change. Native hosted qualification and
executed activation evidence follow after installation checks.

## Executed production checkpoint

Installed application 7b1591527f9ae23a2be121a594b4e6466aa87176 on schema
0058_manual_declarations. All 656 targeted-candidate tests pass locally. The
production host passes 652 isolated tests with four previously recorded SQLite
3.34.1 DROP COLUMN exclusions; these are not claimed as hosted passes. Tests use
unreachable synthetic DB settings. No production data is used by that suite.

Verified 440 installed source/document hashes. All 80 original table counts and
39 CRM/portal/registration/participant old-column fingerprints match across the
quiescent migration. The 612 declarations and 85 invitation drafts are retained;
local_data starts NULL and version 1 for existing records. Source/configuration
and affected declaration/schema SQL backups are retained and gzip-checked. This
is backup verification, not a restore rehearsal. Runtime environment/Supervisor
files are byte-identical; runtime database privileges remain DML-only. Each
short-lived source-bound TLS migration account was removed after use.

The first activation's final status command treated Supervisor's exit 3 for two
intentionally stopped services as an installation failure and restored the prior
source. The additive schema and all data were retained. The orchestration check
was corrected to inspect the four required running services; reactivation passed
without changing the qualified application. Both attempts retain protected backups.
All four required services now run and health is 200. Inactive duplicate portal
and cleanup remain stopped, as before. No public participant gateway files changed.

Read-only installed-form rendering and actual HTTP authentication refusal pass.
A transient, unattached domain object verifies CHF 38,600.00 excluding VAT for
1,000,000 packs/JG-70, without SQL writes or a production test customer/declaration.
Connect registration and participant login return 200; its public staff creation
path returns 404. No invoice, external email, invitation or business record was
created during acceptance. Production authentication/Hub migrations 0059/0060 were
not executed. Human authenticated entry remains available to the owner.

Protected final backup:
`/var/lib/jelastic/vcs/smvs-operations-current/backups/manual-declarations-7b1591527f9a-retry`.
The original pre-migration backup is the adjacent directory without `-retry`.
Source rollback may retain additive schema 0058_manual_declarations; never remove
manual data/calculation history or restore stale production rows to force a
schema downgrade. This is technical pilot evidence, not a QMS-approved baseline.

## Pending-invitation response correction

Owner reports a duplicate-MAH/year refusal for Sintetica. Read-only diagnosis
identifies data year 2025, record 601, an imported Selfdeclaration sent without
packs, sales group or invoice reference. Add Record manual response on that
existing record and a populated duplicate-review form with explicit Save response.
Preserve the immutable staging row and original billing evidence; retain a local
response overlay and event history. MAH/year are fixed. Billing references,
completed responses and stale versions are protected. Editing an unbilled manual
response clears the current calculation and retains prior calculation history.
No schema/configuration change or automatic customer update is required.

44 relevant CRM/fee tests pass on the targeted production branch and development.
The browser flow verifies duplicate-review input preservation, explicit save to
the pending record, fee calculation and correction at 1440/390/320 px without
overflow, using isolated synthetic data only. Native/deployment results follow.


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
