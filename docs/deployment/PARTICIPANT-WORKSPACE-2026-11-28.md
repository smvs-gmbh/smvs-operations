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
