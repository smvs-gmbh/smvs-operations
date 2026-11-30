# Targeted display package on PROD — 2026-11-30

Owner authorisation: deploy the first agreed package, Alert explanation, grouped
pack evidence, country flags, permitted Location/PLU, fuller Original data and a
shared contact/version/copyright footer. This is technical pilot evidence, not
an approved QMS validation baseline.

## Installed scope and provenance

Operations, public Alert Desk gateway and public Connect registration footer use
application commit `4d800cefb6337089af9b4b2e7c1729d675ae48e4` on
`release/prod-manual-declarations`. This backports the tested presentation changes
from DEV/TEST onto installed PROD `effb4486`. Original-data test fixtures use the
retained PROD sign-in policy. Passkey onboarding/recovery changes, scan entry,
VerifyIt integration and automatic Hub closure are excluded. No schema migration
or runtime environment/Supervisor configuration change was performed.

The separate committed Nginx configuration change
`b55b7cc0576c2b4aa9f4aa20a16f199b6f2689b8` adds exactly
`/assets/site-footer.css` using the existing Connect proxy include. The same
configuration change is reconciled into development in `963c802`.
Existing proxy routes, default denial and firewall settings are retained.

## Qualification

- All 670 local tests pass with isolated dummy database configuration. The first
  attempt lacked those required settings and failed; its failures are not counted
  as acceptance. Original-data tests were adapted to existing PROD test helpers.
- On the PROD host, 666 isolated tests pass, with four known SQLite 3.34.1
  migration cases deselected by the previously documented three node selectors
  (one selector is parameterised). Tests have no production database access.
- Chrome synthetic End User case and Original data views pass at 1440, 390 and
  320 pixels without horizontal overflow. Mobile screenshot visually reviewed.
  Source escaping, both participant roles, foreign-location redaction, retained
  source-field provenance and access revocation are covered by automated tests.
- Existing public Connect source matches its expected pre-update baseline.
  Its candidate passes in-memory route/footer probes with backend imports blocked.
  Public gateway imports and footer rendering pass before activation.

## Deployment and acceptance

Operations verifies 447 source/document hashes, 36 protected data-table
fingerprints and unchanged environment/Supervisor bytes. All four required
services run; intentionally inactive duplicate portal/cleanup remain stopped.
Schema remains `0058_manual_declarations`; 612 declarations and 85 drafts are
retained. The installed staff login has the correct footer/version and staff
response routes still require authentication.

The Alert Desk gateway verifies 38 packaged file hashes, preserves its private
configuration and runs normally. Connect registration verifies 18 file hashes,
preserves its configuration and runs normally. Both use the existing runtimes.
Nginx syntax passes and its graceful systemd reload succeeds. The initial reload
attempt used the historical init-script path, which is absent on the current
host; the configuration was restored, then reapplied and reloaded through the
permitted systemd command. Both configuration backups are retained.

Actual HTTPS checks return 200 for `/`, `/confirm`, `/assets/site-footer.css`,
`/alerts/login` and `/alerts/site-footer.css`. All three HTML entry pages show
the expected application version and shared footer. Existing email sign-in UI
remains available. Unauthenticated `/alerts/1/original-data` returns 404 and the
public staff path `/crm/self-declarations/601/response` returns 404. Qualification
and acceptance sent no external email, created no business record/invoice and
performed no Hub/NMVS write. Authenticated production case acceptance by the owner
remains available; it is not represented as an executed human UAT.

## Recovery evidence

- Operations source/configuration backup:
  `/var/lib/jelastic/vcs/smvs-operations-current/backups/presentation-4d800cefb633-native`.
- Previous Alert Desk gateway release:
  `/var/lib/jelastic/vcs/smvs-alert-desk-releases/1a6d2cb17b13d2835e8e465867a65ebaf38169df`.
- Connect source/configuration backup:
  `/var/lib/jelastic/vcs/smvs-connect-direct/backups/presentation-4d800cefb633`.
- Final Nginx backup:
  `/var/lib/nginx/smvs-footer-nginx-backup-b55b7cc0576c-retry`.

Application installers restore prior source/configuration on failure. There is
no DDL rollback for this package. Do not restore stale database rows to revert
presentation code. This checkpoint does not qualify five-year retention,
manipulation-resistant archives or an isolated restore exercise (CHG-003).
Detailed private orchestration/results and synthetic screenshots are retained
under ignored `tmp/presentation-prod-2026-11-30`.
