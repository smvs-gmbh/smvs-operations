# Exception-rule configurator — DEV/TEST deployment, 2026-12-01

Technical pilot evidence for CHG-047. PROD is unchanged and requires its own
package decision. Formal manipulation-resistance/five-year recovery validation
remains pending under CHG-003.

## Installed release

DEV and TEST application: `ac2dc2fcc43d9153a2348859662e284e19ef5583`. Schema: `0067_exception_rules`.
DEV portal and standalone rules worker are running. All six existing TEST services
are running with the existing DB-only rules role; runtime configuration is unchanged.
No new service, notification, Hub API or pack-state change is introduced.

Both environments had no saved legacy automatic policy at migration time. Therefore
no saved rule was created or enabled by deployment. The editable A7 template is
available under New exception rule. Lossless transfer of valid configured legacy
policies (activation, filters, additional evidence requirement and ownership) and
paused transfer of corrupt settings were qualified with synthetic migration tests.
Original legacy revisions, reviews and events are retained, not rewritten.

## Qualification

- Full local suite: 763 passed. Final focused set after guarded-action cases and
  retirement of legacy writes: 78 passed. Initial full run exposed three schema
  expectation failures; schema inventories and complete migration/downgrade chain
  now include the two new rule tables and final full suite passes.
- TEST hosted regressions: 113 passed. Includes predicates, source
  protection, model inventory, migration/legacy transfer and review regression cases.
- Real TEST MySQL rollback probe: exact rule revision, local decision and review
  audit saved together; repeat pass produced no duplicate. All synthetic writes
  rolled back and before/after table counts agree. No persistent activation.
- Chrome: typed condition editor, full-data preview without writes, explicit save/
  activation, one synthetic completion and idempotent repeat; widths 1440/390/320
  without horizontal overflow. Wide/narrow screenshots visually inspected after
  matching input/select heights. Browser JavaScript executes correctly. Optional
  local Node CLI syntax check was unavailable because its Homebrew ICU dependency
  is missing; no host/system package was changed.
- Native schema-to-model comparison and additive migration tests pass. Downgrade
  refuses to discard saved configuration history. Field/operator allowlists,
  type validation, tree size/depth, namespace ownership, stale-version checks,
  same-origin POST and administrator checks are enforced server-side.
- DEV: 7 protected table fingerprints unchanged. TEST:
  45 protected fingerprints and all 82 original table counts unchanged.
- Actual installed TEST list/editor render, all 758 source hashes, health
  200 and paused defaults verified read-only. DEV unauthenticated rule URL returns
  303 to sign-in. TEST public rule URL returns 404; staff access remains protected.

No acceptance-test email or external API call was made. PROD was not modified.

## Scope and operator path

Open `/intelligence/exception-rules` in Operations. Rules have independent names,
versions, activation and bounded progress. The explicit API field catalogue supports
constants, compatible field comparisons, AND/OR and derived PLU-to-alert minutes.
The preview scans all retained exceptions in the current published source namespace,
shows condition matches versus actionable cases and explains the first 25 matches.
It is a scan, not a reservation against concurrent state or overlapping rules.

Actions: mark To do, or use the fixed A7 repeated Export/Destroy evidence profile.
A2/A3 cannot close through predicates. Both actions protect existing work/evidence;
foreign completion ends local support only. Enabled rules run by ID per worker pass;
this is not a configurable global priority system. Review overlaps before activation.
Reason and explicit retained/future acknowledgement are required for enabling.
Pausing versions the configuration and never reverses prior actions. Legacy automatic
settings are read-only; manual Pack Audit Trail tooling remains separate.

## Backups and repair

TEST backup: `/var/lib/jelastic/vcs/smvs-operations-test/backups/exception-rules-ac2dc2fcc43d`.
TEST SQL SHA-256: `685ea6ee7dda65d8f7b2f500ade4b110cc3fe1692c585b51fe9581911661dff2`.
DEV SQL SHA-256: `18f879afbcf1d1458dac0f75170c192f042365c59f28761b6ec94f5733117f6d`.
Private evidence/SQL and runtime configuration remain outside Git under
`tmp/exception-rule-configurator-2026-12-01` and the remote backup directory.

Prefer forward repair after migration. If restoring old source, keep rule workers
stopped: old code cannot honour later generic pause/configuration changes. Never
restore old business rows to reverse an application release. Preserve all rule
revisions and linked decisions. Do not downgrade a schema with saved rules.
