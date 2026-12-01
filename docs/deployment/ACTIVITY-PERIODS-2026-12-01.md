# Activity calendar reporting periods — 2026-12-01

Executed technical pilot evidence for CHG-050; not an approved QMS validation
baseline. No schema, permissions, source import or rule-policy changes.

## Delivered behaviour

Verification, IMT Fulfilment and organisation activity offer Month, Quarter,
Half-year and Year alongside rolling/custom ranges. Default remains the last
30 complete UTC days. Labels and metric coverage state the exact UTC dates.
Calendar comparisons include the complete preceding calendar interval, including
unequal month lengths. Ongoing periods stop yesterday, are labelled In progress
and withhold comparison to a full preceding period. Missing imports remain gaps;
stock counts from Products/Batches/Organisations remain published snapshots.
Existing filters, legacy explicit date URLs and source-namespace isolation remain.

## Source and qualification

DEV/TEST application `f07d12c93afde9b597e4b5f800e170be1708a1d0`, schema unchanged
`0068_merge_exception_rules`. Targeted PROD application `e4dc42d52f1cd43702d795e818551e0526c87a52`,
schema unchanged `0067_prod_exception_rules`. Branch differences remain intentional;
only six Activity application files changed in the PROD candidate.

- Main full suite: 791 passed; targeted PROD local full suite: 778 passed.
- Focused Activity suite: 34 passed locally and all 34 passed on TEST host.
- Isolated PROD-hosted qualification: 773 passed, 5 deselected, 1 warning in 198.64s (0:03:18).
  Known SQLite-platform exclusions are itemised in owner-only staged-tests.json.
  No production database used by qualification fixtures.
- Chrome verifies calendar month dates, quarter form submission and hidden/disabled
  dependent controls at 1440/390/320 px without document overflow. Wide and narrow
  screenshots inspected. Disposable fixture server stopped after verification.
- Local portal restarted preserving its private authentication/configuration.
- TEST swap preserves all 84 table fingerprints and private runtime configuration;
  all six intended services running; 769 installed source hashes verified.
- PROD swap preserves 45 protected table fingerprints and all 83 original
  table counts while stopped. Rule configuration/progress/decisions and .env/
  Supervisor configuration unchanged. Four intended services running; health 200;
  464 installed source hashes verified. No migration/account required.
- Installed TEST/PROD templates rendered in read-only database transactions for
  rolling, month, quarter, half-year and year in both Activity sections. No external
  API, email, Hub write or application mutation performed by acceptance checks.

## Observed production reporting coverage

Read-only PROD acceptance confirms the screenshot corresponds to the default
2026-11-01–2026-11-30 interval: **5’426 Verification transactions, 537 exceptions**,
30/30 days imported. The explicit November calendar period has identical totals;
its comparison is all of October (2026-10-01–2026-10-31), whereas the legacy
rolling comparison is 2026-10-02–2026-10-31.

November IMT: 23’343 transactions, 681 exceptions, 30/30 days imported.
Q3 2026 currently covers 61/92 days. Year 2026 through 2026-11-30 covers 122/334
days; those totals must not be presented as complete quarterly/annual figures.
The UI warns about missing coverage. H1 2026 has no imported days; it is not
represented as zero reported activity. This source-only change imports no history.

## Recovery and retained evidence

PROD backup: `/var/lib/jelastic/vcs/smvs-operations-current/backups/activity-periods-e4dc42d52f1c`.
TEST backup: `/var/lib/jelastic/vcs/smvs-operations-test/backups/activity-periods-f07d12c93afd`.
Source-only rollback restores prior source/configuration metadata and restarts
services, never business rows. Normal enabled workloads resume after restart.
Owner-only ignored evidence: tmp/activity-periods-2026-12-01, including local/native
logs, responsive browser images, staged qualification, deployment results and
read-only acceptance. Private runtime/configuration archives stay outside Git.

Later on 2026-12-01 the owner authorised filling January–July through the existing
User Activity backfill. Both annual sections now cover 334/334 completed UTC days;
the earlier coverage gaps above describe the pre-backfill observation. See
[executed retrieval evidence](ACTIVITY-BACKFILL-2026-12-01.md).
