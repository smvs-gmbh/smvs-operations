# Filtered alert workload overview — 2026-12-02

Technical pilot checkpoint for CHG-054, not approved QMS validation.

Initial read-only PROD inventory: 23,203 retained source alerts, 18,130 valid
local completions, 5,073 locally open and no stale reviews. The active A7 rule
has 17,880 cumulative actions with its saved Closing Note; no settings, cursor,
notes or previous decisions are changed by this display package. Normal worker
activity can change these figures after this observation.

The former Retained alerts card represented all source records, including
locally completed cases. The new three workload tiles describe the filtered
selection; retained inventory remains as explicitly global context. Aggregate
the same SQL as pagination, including saved view conditions, before page limits.
Only resolved decisions matching the current source hash count as completed.
No inferred Hub closure, source deletion or reconstruction of old closing notes.
Foreign-support decisions retain their original basis and jurisdiction meaning;
the shared display wording becomes Local processing completed.

Regression coverage includes 49 synthetic records, multiple pages, period,
market, native case-status/search/date-quality/to-do/response filters, custom
SQL view conditions/sorting, saved-view totals, zero results, stale decisions
and unchanged original source/closing-note evidence. Existing Hub permission
regression checks no private Hub section and no calls, while allowing the
new generic explanation of local-vs-Hub completion.

No migration or configuration change. Restore the previous source release and
manifest to roll back; preserve current business/authentication/rule data.
System-wide retention/manipulation-resistance validation remains separate.
Executed qualification/deployment evidence follows. Ignored technical workspace:
tmp/alert-overview-2026-12-02.


Local qualification: 811 main and 798 targeted PROD full-suite tests pass.
Focused completion/rule tests: 51 passing. Overview/exception/saved-view
regressions pass, including native and Configure view response scopes, to-do
all-date semantics, empty selections and totals independent of the visible page.
Chrome applies Case status through Configure view, observes updated metrics
and verifies all/open/completed/page-two selections at 1440/390/320 px without
horizontal overflow. Wide layout inspected. Native read-only PROD MySQL
qualification matches independent full-inventory counts: all 23,203 / open
5,073 / locally completed 18,130; the session has no pending writes.
