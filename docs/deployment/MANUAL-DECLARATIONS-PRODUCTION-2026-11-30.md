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
