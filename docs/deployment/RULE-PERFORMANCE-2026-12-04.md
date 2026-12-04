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
