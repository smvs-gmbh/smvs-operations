# Retire additional Pack Audit rule requirement — 2026-12-04

CHG-058. Source-only DEV/TEST and targeted PROD rollout. No schema change.
Remove the editor control, form parameter and automatic report check from both
generic and legacy evaluators. Increment evaluator identities for future evidence.
Keep all Exception/PLU predicates and collaboration/precedence guards. Keep manual
Pack Audit reports, retrieval and investigation intact.

Old configuration/revision rows are not rewritten. Retired boolean keys are
accepted but inert; owner saves omit them in the new revision. Future decisions
record effective settings and separately retain any old stored configuration.
Existing decisions, notes and revision evidence remain untouched.

Qualification: full local test suite, targeted isolated hosted regression suites,
Chrome desktop/mobile condition editing and A54/EU read-only preview. Source-only
installation fingerprints data while services are stopped, checks runtime settings,
manifest, services and health, and retains source rollback backups. No Hub writes.
This is technical pilot evidence, not approved QMS validation.


## Executed source rollout

DEV/TEST `5e32a9ed237fc3741ef8e75278b955270f4e6612`; targeted PROD `29a43a43c22d650377ed94aebde03f618941d354`. Both source
branches are committed and pushed. Full local suites pass: DEV 855, PROD 842.
Hosted isolated regression suites: TEST 128, PROD
127 passed, 1 warning in 64.14s (0:01:04). No test deselections or production database access in pytest.
Chrome verifies two A54/EU conditions, editable new-rule form, read-only preview,
absent retired control, preserved name/note, 1440/390 px layouts and failure guards.

TEST verifies 805 files and 87 table fingerprints; PROD verifies
482 files, 48 protected table fingerprints and all 86 table counts.
Schemas/runtime settings are preserved. Installed PROD renders the updated form
and content-hashed script; public bytes match `b5e6a7a6e22a2f0f`. The A7
policy remains enabled; A54 remains paused. Stored policy conditions, activation,
order, technical revision, old notes and decisions are not rewritten. No schema
migration, automatic report retrieval, email or Hub write. Individual Pack Audit
retrieval/investigation tests remain in the passing full suites. DEV portal and
worker restarted with their original private configuration; health 200.

Rollback backups:
- TEST: `/var/lib/jelastic/vcs/smvs-operations-test/backups/remove-rule-audit-5e32a9ed237f`
- PROD: `/var/lib/jelastic/vcs/smvs-operations-current/backups/remove-rule-audit-29a43a43c22d`

Source/preservation qualification and browser evidence are retained in the ignored
technical workspace and private server backups. This is a technical pilot
checkpoint, not an approved QMS validation baseline.
