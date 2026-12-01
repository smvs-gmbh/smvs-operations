# Production User Activity historical fill — 2026-12-01

Owner requested User Activity from 2026-01-01 to support annual reporting.
This is an operational data retrieval using the existing qualified import path,
not an application/schema deployment or approved QMS validation baseline.

## Executed scope

Before retrieval, Verification and IMT Fulfilment each covered 122 complete UTC
days, 2026-08-01–2026-11-30. The missing 212 days (January–July) were requested as
seven calendar-month backfills through the existing enqueue command. The normal
PROD Operations scheduler executed them serially under its source mutex. All seven
succeeded on their first attempt. No schedule configuration or automatic cadence
was changed; no historical Exceptions API or Daily Snapshot import was requested.

PROD Operations application remains e4dc42d52f1cd43702d795e818551e0526c87a52 and
schema remains 0067_prod_exception_rules. Runtime/schema/source namespace were
checked before enqueueing. The API origin matches the published participant
namespace, nmvs-origin:https://api-ch.nmvo.eu. No DEV/TEST data copy was performed.

## Retained source traceability

| Requested UTC interval | Manual request | Integration job | Processing run | Publication |
| --- | ---: | ---: | ---: | ---: |
| 2026-01-01–2026-01-31 | 25 | 653 | 551 | 32 |
| 2026-02-01–2026-02-28 | 26 | 654 | 552 | 33 |
| 2026-03-01–2026-03-31 | 27 | 655 | 553 | 34 |
| 2026-04-01–2026-04-30 | 28 | 656 | 554 | 35 |
| 2026-05-01–2026-05-31 | 29 | 657 | 555 | 36 |
| 2026-06-01–2026-06-30 | 30 | 658 | 556 | 37 |
| 2026-07-01–2026-07-31 | 31 | 659 | 557 | 38 |

Each successful execution was matched to its exact accepted publication,
processing run, original workbook artifact and content SHA-256. Acquisition and
workbook dates match each requested interval. Request and observed workbook
metadata confirm Synthetic Monitoring=False and Activity Days Only=False.
Original reports, extraction evidence and publication provenance remain in the
normal retained integration tables. No source field was fabricated to fill gaps.

## Read-only acceptance

Both installed Activity sections render 2026-01-01–2026-11-30 with **334/334** days.
Q3 and H1 also render with full selected-date coverage. Year 2026 remains correctly
labelled In progress and excludes the unfinished calendar year/UTC days. Comparison
against a complete prior year remains withheld while 2026 is in progress.

| Section | Transactions | Reported exceptions | Imported / selected days |
| --- | ---: | ---: | ---: |
| Verification | 93’963 | 4’287 | 334 / 334 |
| IMT Fulfilment | 311’755 | 13’608 | 334 / 334 |

These are reported activity exceptions, not a count of confirmed falsification
cases or locally open/closed alerts. Counts cover January–November, not all of 2026.

The pre-existing August–November aggregates were rechecked unchanged:
Verification 24’019 transactions / 2’059 exceptions; IMT 46’978 / 1’779, each 122 days.
November remains Verification 5’426 / 537 and IMT 23’343 / 681, each 30/30 days.
Installed source manifest hashes and unchanged schema were verified. Acceptance
transactions were read-only and triggered no external requests or modifications.

Owner-only ignored receipts and executed scripts are under
`tmp/activity-backfill-2026-12-01`: before.json, requests.json, progress.json,
provenance-acceptance.json and verify-acceptance.json. Reports/credentials are not
copied into Git. CHG-003 retention/manipulation/recovery validation remains separate.

Open [Verification annual view](https://operations.smvs-gmbh.ch/activity/verification?period=year&year=2026)
or [IMT annual view](https://operations.smvs-gmbh.ch/activity/imt?period=year&year=2026).
