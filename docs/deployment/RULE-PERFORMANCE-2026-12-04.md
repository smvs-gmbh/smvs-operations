# Bounded rule catch-up — 2026-12-04

CHG-059. Owner authorises stopping the PROD scheduler while this source-only
change is prepared and restarting it after qualification. Portal/mail remain
available; imports/report jobs also pause with this shared scheduler.

The former worker scanned every retained row in 100-row batches with 15-second
pauses. Safe positive mapped-field conditions now prefilter local-completion
candidates in SQL. Unsupported conditions remain broad; the existing Python
source evaluator, source consistency, protection and precedence checks still
make every decision under the namespace/rule/record locks. Already resolved or
review-marked cases are excluded because the existing policy protects them.

Each enabled rule gets up to 100 recently observed candidates in its first batch,
plus up to 100 ID-ordered backlog candidates, deduplicated. A recent-lane action
never advances the historical cursor past unprocessed rows. Old changed data is
covered by the recent-observation lane and subsequent repeated backlog sweeps.
Each later batch contains up to 100 rows and commits independently. Catch-up is
bounded to 8 seconds between batches and at most 32 transactions per poll; a
single transaction can exceed that time budget. Least-recently served rules run
first to avoid starvation; configured action precedence is checked independently
for each record. Cancellation is checked between batches. The scheduler retains
its 15-second outer poll and continues other imports/report tasks between passes.

No event queue or hard real-time guarantee is claimed. Source updates not in the
bounded recent window are caught by subsequent backlog sweeps. No schema or rule
configuration/revision reset is necessary. Evaluation counts now count selected
candidates, rather than every unrelated retained exception.

Qualification includes regression suites, conservative-OR/raw-value/protection
cases, bounded catch-up, recent/new and changed-old source, cross-rule precedence,
shutdown and native MySQL rolled-back synthetic fixtures. Installation preserves
source/configuration/decision fingerprints while services are stopped; subsequent
actions by already enabled owner policies are normal authorised processing.
Rollback uses retained source/configuration backups. Technical pilot qualification
is not an approved QMS validation baseline.


## Executed rollout and catch-up observation

DEV/TEST source `9fd7b255e7cc2adb7d39d94a19ba5115a70908ec`; targeted PROD `cada437e50cce81e63b22cd7e5acda1a22be7975`.
Both application branches committed/pushed. Full local suites: DEV 861, PROD 848.
Hosted isolated suites: TEST 156, PROD 155; no exclusions or
production DB access in pytest. Native MySQL verifies conservative selection and
priority with 250 unrelated and 5 matching records in 0.596 seconds;
synthetic data rolled back. This fixture timing is not a production benchmark.

TEST: 807 file hashes, all 87 table fingerprints preserved. PROD:
482 files, 48 protected fingerprints and all 86 table counts
preserved at installation. Runtime settings/schemas, owner rule configuration,
activation/order/technical revisions and existing audit are unchanged. Health 200;
all intended services running after the authorised temporary scheduler stop.
Original import schedules remain configured and resume with the shared scheduler.
No new Hub action or email is introduced by the rule optimisation.

Read-only observation `2026-12-04 18:03:28.667530+00:00` after normal enabled-policy processing:
A52 967 locally completed out of
971; A54
34 out of 34.
Example `CH-NCM-RGZ-MVE-HK9-YG2` has local review status
`resolved`. Matching/remaining scope is recorded in the private
read-only verification. These are normal actions under already enabled owner
policies, not a bulk status rewrite. Every completion keeps its rule evidence/note.

Rollback backups:
- TEST: `/var/lib/jelastic/vcs/smvs-operations-test/backups/rule-performance-9fd7b255e7cc`
- PROD: `/var/lib/jelastic/vcs/smvs-operations-current/backups/rule-performance-cada437e50cc`

Technical source/preservation/worker evidence retained in the ignored task folder
and private backups. This checkpoint is not QMS validation approval.
