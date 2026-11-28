# Participant workspace consistency — CHG-037

Cases, templates and My account share the same six-link navigation. Templates
use the existing portal workspace stylesheet, header, width and controls. Account
responses expose a boolean derived from the authenticated CRM organisation's
reserved smoke identity; no request parameter or display-name inference is used.
The banner includes profile context and empty template-list context. TEST retains
its environment-wide notice; real production organisations get no synthetic badge.
The local synthetic workspace and protected staff template previews explicitly
serve the same fixed CSS asset. Other files remain inaccessible through that route.

Source-only deployment on schema 0058; no migrations, dependencies, configuration,
invitations, mail or data changes. Preserve current TEST source/configuration and
PROD source manifests before installation. Retain current runtimes and source
rollback copies. Verify TEST and PROD manifests/services and configuration hashes;
compare protected participant data hashes before/after restarting processes. No
participant sessions or invitations may be fabricated for deployment acceptance.

Development browser checks use disposable local render contexts at 1440/390 px,
with matching navigation/header geometry, one active tab, six links, a synthetic
banner and no horizontal overflow on all three pages. In-memory endpoint tests
exercise actual role/session authorisation and server-derived account context.
Hosted public checks are unauthenticated; live authenticated browser acceptance
continues through the owner's existing sessions.

## Executed checkpoint — 2026-11-28

Application commit `7345a71d92cdf71da3435c886e15e39212da5e4c` is installed
in DEV, TEST and PROD. DEV loopback API, gateway, existing synthetic workspace
and staff portal were restarted with preserved private configuration. Local
workspace role-session renewal on startup follows the existing disposable fixture
behaviour; findings were not reset.

TEST runs the committed full candidate with 711 verified files and all four
processes in its new release directory. All 80 table fingerprints and private
runtime configuration are unchanged. Previous source remains in release
`511caf4bdaf91ee83eebb116f193bb4638938cab`; protected deployment backup is
`backups/workspace-ui-7345a71d92cd`. Five new hosted regressions pass in an
isolated SQLite fixture with no production/test database credentials.

PROD has 434 Operations hashes and 32 minimal gateway hashes verified. All four
Operations services and gateway run successfully. Thirty-six original CRM,
participant and staff-authentication table fingerprints match before/after the
source change; configuration and schema 0058 are unchanged. Protected rollback
source/configuration is at Operations
`backups/workspace-ui-7345a71d92cd-native/source-config-before.tar.gz`; previous
gateway source `e5cc5887c85147a84e407a98ee9ea0adea6450ae` and runtime are retained.

Development suite: 646 passed, one existing Starlette/httpx deprecation warning;
targeted authentication/templates/smoke suite: 34 passed. Five new Ops-hosted
regressions also pass. Chrome desktop/mobile checks show matching menu/header
geometry, exactly one active tab and no horizontal overflow on all three pages.
Public DEV/TEST/PROD sign-in/account and stylesheet checks return 200; TEST
retains its banner. Local workspace portal CSS returns 200. Anonymous PROD
requests correctly carry no synthetic identity. No hosted participant session,
invitation, email or finding was created by these checks. Owner reload/acceptance
uses their existing participant session.

[Secret-free execution evidence](../validation/evidence/participant-workspace-2026-11-28.json).
This is an executed pilot checkpoint, not formal QMS approval.
