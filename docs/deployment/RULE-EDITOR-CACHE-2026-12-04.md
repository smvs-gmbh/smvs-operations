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
