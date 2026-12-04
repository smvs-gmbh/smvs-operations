# Rule editor browser cache correction — 2026-12-04

CHG-057 technical pilot checkpoint, not approved QMS validation. Owner reports
an empty Conditions section on a new A54 form. A cached older script referencing
the removed rule-action select reproduces the failure on the newer radio UI.
A fresh browser-only test did not reveal this compatibility path.

The editor and order scripts now use content-hashed query URLs. Matching assets
are selected automatically whenever the code changes. Conditions render before
optional action controls; direct selectors avoid named-form collection ambiguity.
A visible loading/error message replaces the silent blank area. Save, activation
and preview remain disabled until the condition editor successfully initialises.
The existing pause action remains available without requiring unsaved conditions.
Malformed catalogue data produces an explicit error and keeps submission blocked.

Regression coverage: HTTP-rendered script hash must match the served bytes; new
forms are initially guarded. Chrome warms an incompatible prior script, reproduces
zero condition rows with an unversioned URL, then loads the fingerprinted new form.
Enter A54 AND sourceMarket EU, preview one eligible synthetic case and retain
entered name/note. Desktop/mobile and malformed-catalogue failure paths are checked.
No production rule is created, changed, enabled or preview-applied by deployment.

Source-only correction, no schema or configuration migration, rule/condition
semantics change, Hub write, pack-state change or email. Preserve original notes,
priorities, decisions and audits. Commit tested source before installation.
Rollback through recorded source/configuration backups and manifests.
Executed evidence follows. Ignored workspace tmp/rule-editor-cache-2026-12-04.


## Executed correction

DEV/TEST source `83e7e9fb04640cbb687440c653bb0a3b38889baf`; targeted PROD Operations source
`ff6a22134883b97f8994b01b16f5b9cd324f715a`. Both application branches are committed and pushed.
68 focused regression checks pass locally and on each host, with no test
deselections or production DB access in pytest. Chrome reproduces the old
unversioned-cache failure and verifies the fingerprinted new-rule form, two
A54/EU condition rows, read-only preview, preserved entered name/Closing Note,
1440/390 px layouts and guarded malformed-catalogue failure.

TEST verifies 803 files and all 87 data-table fingerprints. PROD
verifies 482 files, 48 protected data-table fingerprints and all 86
table counts. Runtime configuration, schemas and existing policy configuration,
activation, technical state, notes and decisions are unchanged. Intended services
are running; health 200. No schema migration, policy update, Hub call or email.

Installed PROD renders the content-hashed editor URL and initial submission
guards. The public HTTPS script bytes match the rendered revision
`6ad66809df0bce39` and the qualified source. Browser regression uses a
disposable synthetic workspace; no production rule is created or activated.

Rollback/source backups:
- TEST: `/var/lib/jelastic/vcs/smvs-operations-test/backups/rule-editor-cache-83e7e9fb0464`
- PROD: `/var/lib/jelastic/vcs/smvs-operations-current/backups/rule-editor-cache-ff6a22134883`

Source, browser and preservation evidence is retained in the ignored technical
workspace/private server backups. This is a technical pilot checkpoint, not
QMS validation approval.
