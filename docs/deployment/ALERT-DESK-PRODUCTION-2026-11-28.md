# Operations and Alert Desk production rollout — 2026-11-28

CHG-035. **Installed and publicly active.** This is executed deployment evidence,
not QMS baseline approval or a complete penetration-test conclusion.

| Item | Installed result |
| --- | --- |
| Application source | `8951969bdcf576185a9950c899eafab886abcf18` |
| Previous Operations source | `9c04152ec605ffa04d3311ca8dc7fd901e4b71ee` |
| Operations schema | `0058_alert_desk_attachments` (previously 0054) |
| Private staff entry | `https://operations.smvs-gmbh.ch` — existing private access/authentication retained |
| Public participant entry | `https://connect.smvs-gmbh.ch/alerts` |
| Private participant API | Existing verified TLS 8443, exact `/v1/alert-desk` mount |
| Initial mail-recipient allow-list | `reinhold.sojer@smvo.ch`, `nicolas.florin@smvo.ch` |

The allow-list permits sending to those addresses only; it does not create an
organisation assignment, invitation, session or participant account. The first
production access still requires an Operations invitation to a correctly assigned
CRM contact. TEST accounts, sessions and passkeys were not migrated. Domain-bound
TEST passkeys do not establish production access. No business finding or real
participant account was created during deployment acceptance.

## Source, data and process preservation

Operations has **430 verified source/document hashes**. Its four existing active
services (HTTPS portal, scheduler, registration API and registration mail) run from
the new source using a separate Python environment. The duplicate HTTP portal and
cleanup service remain stopped. The old Python environment is retained. The
Operations runtime's `.venv` reference uses the retained
`smvs-operations-release-80f3fa478d77/.venv` environment; retain that directory as
well as release `8951969bdcf5` when pruning release folders.

Migrations 0055–0058 add nine tables, taking 71 original base tables to 80. The
original 70 data tables (excluding Alembic's version table) retain their row
counts. Full streamed fingerprints match for 29 protected CRM, portal,
registration and existing participant tables. Alembic's revision is deliberately
updated. These preservation comparisons were taken immediately after migration,
before normal workers resumed; later expected job/auth-control records may change.
A temporary migration identity, restricted to `smvs_operations` and the
Operations source host, was removed after migration. Runtime DB privileges remain
SELECT/INSERT/UPDATE/DELETE, without DDL. Other application schemas were not
migrated. VerifyIt functional acceptance was not performed.

Connect's ten registration source files already matched the candidate exactly;
no registration relay code replacement was necessary. Its paths, credentials,
128 KiB request limit and existing process remain intact. Apache/Nginx add the
participant route with a distinct include, cookies, overwritten source IP and
bounded body/rate settings. Participant gateway has 32 verified source/assets
files and its own retained `.venv-runtime` inside the committed release directory;
it no longer depends on the earlier gateway staging directory. It has no DB/mail
credentials or backend/DB Python modules. Its independent Supervisor and existing
committed idempotent launcher have reboot/minute recovery entries; previous cron
entries were backed up and preserved. Reboot recovery was configured, not tested
by rebooting the shared node.

## Executed checks

- **641 development tests passed** with patched certifi 2026.11.20. The launch-root
  correction additionally passed 12 boundary regressions before deployment.
- Initial isolated server execution: 637 passed and four historical SQLite
  downgrade cases failed because SQLite 3.34.1 lacks `DROP COLUMN`. The final
  committed candidate was re-run with these explicit exclusions: **637 passed,
  four deselected**. These cases pass on DEV and are not claimed as hosted passes.
  Native MySQL 0054→0058 forward migration completed with preservation checks.
- Existing private CA/hostname verification succeeds. Native private API checks
  confirm the participant bearer cannot invoke registration; registration bearer
  cannot invoke participant API; anonymous participant access is denied. No
  business writes were made by these private command-boundary checks.
- Apache and Nginx syntax checks passed before reload. Nginx was reloaded through
  its authorised systemd service; the initial init-script method failed and its
  configuration was restored before the successful systemd application.
- Public root registration, `/alerts`, login, CSS and the new logo return 200.
  Logo content matches the committed asset. Production login has no TEST banner
  and retains CSP. Private staff/docs/config paths and unauthenticated case access
  return 404. Foreign/missing Origin is denied; wrong Host returns 421; HTTP
  redirects to the fixed HTTPS origin. Invalid sign-in token returns 403 without
  issuing a session. An unknown reserved-domain email receives the neutral reply
  and no session; this exercised normal throttle storage, not a real invitation.
- Same SendGrid key, sender and Template ID are configured, as authorised. The
  owner confirms the shared template adaptation. A sandbox request from Operations
  returned **200**, with Boolean `sandbox_mode.enable=true` and a reserved-domain
  recipient. **No email was delivered.** This validates transport/request shape,
  not template rendering, real delivery or browser login. See
  [SendGrid sandbox semantics](https://www.twilio.com/docs/sendgrid/for-developers/sending-email/sandbox-mode).
- No real invitation, participant passkey or cross-organisation session was seeded
  on PROD. Browser passkey enrolment, actual mail rendering/delivery and real-role
  workflow acceptance remain owner-led. Existing role/source/Location checks have
  supporting development/isolated regression evidence, not seeded PROD proof.

All results, versions, statuses and scoped limitations are in the
[secret-free evidence](../validation/evidence/production-rollout-2026-11-28.json).
Source/config/credential-bearing logs and archives remain private outside Git.

## Backups and rollback

Fresh consistent native DB backup is retained on node 220544:

`/home/jelastic/backups/smvs-operations/operations-20261128T125158953207Z`

Compressed size: 494,005,034 bytes. SHA-256:
`e4195c61b29b3ed15a17deeb350f0ff3e820cc615d8c07d4979de700beb53128`.
Checksum and gzip integrity verified; decoded size 2,569,815,322 bytes. **A restore
rehearsal was not performed.** Do not equate archive verification with recovery.

Protected complete old source/config archive:

`/var/lib/jelastic/vcs/smvs-operations-current/backups/production-activation-8951969bdcf5/source-config-before-complete.tar.gz`

All 399 prior manifest entries are verified within it. It includes the previous
user guide, reconstructed from its Git revision and matched against the saved
original hash, alongside private environment, Supervisor and TLS files. Never
place this archive in a web root or publish it. Per-node proxy/cron backups and
file references are retained in the deployment evidence.

Contain participant exposure first by restoring Nginx's previous `ssl.conf`,
checking syntax and reloading with the authorised `systemctl reload nginx` path.
Existing registration routes must remain available. Stop the separate gateway
through its Supervisor. For full Operations rollback, stop the four affected
services, restore the **complete** source/config archive and previous Supervisor
configuration, remove newly introduced source files absent from the saved old
manifest, reread/update Supervisor and verify old service health. Restore the old
`.env`/program environment together: changing only the production flag while
leaving private-origin settings in place is not the documented rollback path.

Keep schema 0058/new retained tables; do not drop/downgrade them or overwrite newer
business records with the backup as a routine code rollback. A reviewed database
recovery decision is separate from restoring application files. A process stop
cannot undo a prior disclosure. Keep new releases and evidence for investigation.

## Remaining firewall action — SR28-08

Both Connect nodes cannot connect to either MySQL node on TCP 3306. They **can**
connect to the ProxySQL frontends on TCP 3306:

| Node | Verified private IP | Required action |
| --- | --- | --- |
| 220547 | `10.100.36.113` | Apply the same two source-specific Connect denies. |
| 220548 | `10.100.36.114` | Apply the same two source-specific Connect denies. |

In database environment `env-5568720`, ProxySQL **incoming rules**, before the
broad ALLOW: priority 900, TCP 3306, source `10.100.37.96/32`, DENY; priority 910,
TCP 3306, source `10.100.37.97/32`, DENY. Preserve platform infrastructure and
other source rules. This targeted change avoids replacing the general allowance
with an Operations-only rule before VerifyIt/cluster/backup sources are known.

No database authentication or query through these paths was attempted. This is
confirmed unnecessary network reachability, not a demonstrated database breach.
SR28-08 remains **partially mitigated** until proxy paths and complete intended
boundaries are checked. Jelastic persistent rule editing is not available through
the present SSH permissions. Other SAR-001 findings and full independent
penetration testing remain open; these bounded tests do not establish complete
security or approved validation.
