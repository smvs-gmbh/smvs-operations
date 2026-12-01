# Local Closing Note and PROD rule configurator — 2026-12-01

Executed technical pilot deployment for CHG-047/048. This record supersedes the
prior DEV/TEST-only boundary for the generic configurator. It is not an approved
QMS validation baseline; CHG-003 retention/manipulation/recovery validation remains open.

## Behaviour

The generic exception-rule configurator now includes an optional Local closing
note, maximum 1,000 characters, for complete_a7_repeat only. The configuration
reason and technical finding remain separate. Preview displays the proposed note;
each subsequent local completion copies it with exact rule configuration/version
into its resolution and transactional review event. RCA and Audit trail display
escaped multiline text. Later edits do not modify earlier notes or decisions.
Mark-for-review rejects a nonempty closing note. Old three-key configuration
snapshots retain their exact shape and remain valid; no note backfill is performed.

The fixed A7 evidence profile and all source, responsibility, investigation and
existing-decision guards remain. A2/A3 stay manual. Foreign completions end local
SMVS support. No closure, reason, message, pack-state write or email is sent to AMS.
Hub write integration is explicitly deferred until IQE qualification (CHG-048).
Future testing must include National/NMVO scope and foreign-market ownership,
allowed reasons/status transitions, archives, duplicate/timeout reconciliation,
message-vs-customReason semantics and success confirmed by the Hub.

## Installed scope

| Environment | Application | Schema |
|---|---|---|
| DEV / TEST | `d2a0abd2ce755c9f0d8883e624b838685f81dec8` | `0068_merge_exception_rules` |
| PROD Operations | `e3618f3000f0e3b181a308c565363abb8a9de43c` | `0067_prod_exception_rules` |

PROD is the targeted release branch: only the rule package, note UI and its two
new schema tables are included. No Hub-sync/scan migration or module was copied.
Public gateway/Connect and authentication/session configuration remain unchanged.
DEV/TEST merge joins the identical PROD migration path without rewriting saved
rules or legacy decisions. The branch difference is deliberate; later documentation
checkpoints do not alter these installed application versions.

Both deployed datasets had no saved legacy automatic policy: transfer count zero.
Rule templates are available but there are no saved/enabled PROD rules. No rule
was activated and no case completed by installation. Saved legacy settings, if
present, transfer with valid activation preserved; that path is covered by tests.

## Qualification and acceptance

- Main full suite: 769 passed. Targeted local-note suite: 42 passed, covering exact
  revision/decision/event note retention, no retroactive changes, old snapshots,
  length/type restrictions, marking exclusion, preview/save and HTML escaping.
- Targeted PROD full suite: 756 passed. PROD-hosted isolated suite:
  751 passed, 5 deselected, 1 warning in 196.93s (0:03:16). The five known SQLite-platform cases are itemised in
  staged-tests.json; no production DB access was used in hosted qualification.
- TEST hosted regression set: 119 passed. Actual MySQL rollback
  probe verifies note + exact revision + decision + audit, idempotent repeat, and
  actual RCA/Audit rendering. All writes rolled back; no persistent activation.
- Chrome verifies note entry, preview, explicit save/activation, exact resulting
  note, one synthetic completion and idempotency. Wide/narrow screenshots inspected;
  1440/390/320 px have no horizontal overflow. Browser fixture server stopped.
- DEV: 9 protected table fingerprints unchanged. TEST:
  47 protected fingerprints and all 84 original table counts preserved.
- PROD: 43 protected fingerprints and all 81 original table counts
  preserved during migration. Existing reviews/events unchanged. Private runtime
  .env/Supervisor configuration byte-identical. All four intended services running;
  loopback portal and cleanup services remain intentionally stopped. Health 200.
- Installed PROD rule list/editor and local note field render read-only. All
  460 installed source hashes match. Runtime retains schema-wide DML only;
  temporary source-bound TLS migration identity removed. Public Alert Desk login
  returns 200; public configurator path returns 404. Staff authentication retained.

## Backup and repair

PROD: `/var/lib/jelastic/vcs/smvs-operations-current/backups/local-closing-note-e3618f3000f0`.
PROD SQL SHA-256: `1dc6f6de12a0c32ae66a9f127460e1492a00f1f66bfa93b944b7f0eae351e39b`.
TEST: `/var/lib/jelastic/vcs/smvs-operations-test/backups/local-closing-note-d2a0abd2ce75`.
TEST SQL SHA-256: `67dbf83a51b98d182777b751bd07462b4b9f4ff4b257277090bce5649f6e1feb`.
DEV SQL SHA-256: `5660be8fa7876ba97f5a246c0cdf092cf54ad3173d43968f79e132f2b37c9107`.

Owner-only ignored evidence: tmp/local-closing-note-2026-12-01, including source/
schema qualification, MySQL rollback checks, browser results, deployed acceptance
and migration-account-cleanup.json. Secret configuration and SQL are outside Git.

Once generic rule ownership/settings exist, use forward repair. Old workers cannot
honour later generic pauses; keep them stopped if temporarily restoring old source.
Downgrade refuses to discard saved rule history. Never restore business rows just
to undo an application package. No existing policy, note or decision was rewritten.
