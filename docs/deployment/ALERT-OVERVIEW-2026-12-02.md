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


## Executed checkpoint

Owner confirms the three figures for the current selection. DEV/TEST application
f7f28bf0eda5f9cd034da1c3679ac49e7e88622a and targeted PROD Operations
78ad62ffa726e4b0092303e83cc0edddc6e2e868 are installed. Schemas remain
0069_obp_reports and 0069_prod_obp_reports respectively.

- Full local suites: 811 main / 798 targeted PROD passed.
- The six relevant hosted regression suites pass all 80 tests on TEST and on
  the PROD-host staging workspace (overview, exception views/Hub permission,
  personal views, completion, rules and CSV). This is focused hosted
  qualification, not another hosted full-suite run; no production database
  is accessed by those tests. No selected test was deselected.
- Chrome applies Case status in Configure view and verifies summary changes
  and all/open/completed/page-two selections at 1440/390/320 px. The 12
  layouts have no horizontal overflow. Wide screenshot inspected; disposable
  browser fixture stopped. No original production data is copied locally.
- Native read-only MySQL and actual post-deployment template rendering agree:
  all 23,203 = 5,073 locally open + 18,130 locally completed. Open-only shows
  5,073 / 5,073 / 0; completed-only shows 18,130 / 0 / 18,130. These are
  full-range/all-condition acceptance scopes, not an assertion that every
  user's saved view must show the same figures. No pending ORM writes.
- Actual retained resolved decisions render Local processing completed.
  The existing rule remains enabled at version 1 with exactly the same
  configuration/Closing Note. Existing decisions are not relabelled in storage.

TEST verifies 795 source files, identical fingerprints for all 87 tables during
the stopped-service transition and byte-identical runtime configuration. All
six services are running. PROD verifies 480 source files, 86 identical original
table counts and 48 protected fingerprints, including CRM/identity, OBP reports,
rule/cursor/revision, review and event data. Four intended services run; the two
intentionally stopped services remain stopped. Normal rule execution resumes
after restart. No configuration, rule activation, migration, email or Hub call
is performed by this package.

HTTP checks confirm unauthenticated Exceptions redirects on DEV/TEST/PROD,
public Connect/TEST refusal and all three expected login-footer source versions.
The previously closed local TEST SSH tunnel was reopened for this verification;
no server firewall or authentication setting changed. The internal rendering
check uses an existing principal without creating a session and is not a new
interactive passkey test. PROD Connect deployment is unchanged.

Recovery references:

- TEST: /var/lib/jelastic/vcs/smvs-operations-test/backups/alert-overview-f7f28bf0eda5;
  previous release 0504e2774e1e11e65326ed48984a8fb23977e577.
- PROD: /var/lib/jelastic/vcs/smvs-operations-current/backups/alert-overview-78ad62ffa726;
  previous source 7c9903f5af3f8c7cf3f16ebfab2910c52957d260.

Rollback restores source/manifest references and restarts the intended services.
Keep current business/authentication/rule data; no database downgrade or stale
backup restore is appropriate. This documentation-only checkpoint does not
change the deployed application commits. IQE Hub-write qualification, reason
mapping/eligibility and system-wide retention/manipulation validation remain
separate pending work. No periodic Hub check has been activated.
