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
