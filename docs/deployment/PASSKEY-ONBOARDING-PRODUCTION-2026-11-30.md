# Targeted passkey onboarding on PROD — 2026-11-30

Owner authorises the next package, CHG-040 passkey onboarding and Operations
recovery, after the display rollout. This is technical pilot evidence, not an
approved QMS validation baseline.

## Installed scope

Operations and the public Alert Desk gateway use application
`45074a7c5bab30dcb38531ec6c10f9556e9e03be` on the production release branch.
The preceding application was `4d800cef`. This package contains passkey-only return
sign-in, setup-only mailbox invitations, user-verified passkey enrolment, last-key
protection, audited recovery and explicit reset/reissue from authorised Operations
staff. Existing sender, SendGrid key/template and gateway/private origin settings
are preserved. No real invitation or email was sent by qualification/activation.

A setup invitation is valid for 24 hours and still requires its mailbox code.
After code verification, the setup session lasts 15 minutes and can manage initial
passkey enrolment only. It cannot read cases, templates or attachments. Enrolment
revokes that setup session and rotates to a participant session lasting at most
eight hours. Ordinary key management requires sign-in proof within ten minutes.
Resend setup refuses to revoke an existing passkey; explicit reset requires a
10–1,000 character identity-check/recovery reason and revokes scoped keys/sessions.
Revocation commits before mail delivery; a delivery failure can be reviewed/retried.

Returning email magic links, scope-selection authentication and legacy single-case
mail capabilities cannot create participant access. The retired magic-request
endpoint returns neutral passkey guidance without sending mail. Existing staff
Operations sign-in and public registration on Connect retain their prior policy.

## Migration boundary

The installed schema is `0063_merge_passkey_manual`. The verified upgrade path
from `0058_manual_declarations` contains only `0059_passkey_onboarding` and the
no-op join `0063_merge_passkey_manual`. Existing credentials and all business
records are retained; pre-policy sessions and single-case capabilities are
invalidated, login tokens removed and a policy activation event retained.
No Hub schema, polling policy, scan resolver or VerifyIt feature was installed.

Development records the same no-op join and `0064_merge_production_passkey`, which
reconciles its already later Hub/manual graph. DEV/TEST runtime/schema were not
upgraded by this production package. Never upgrade PROD to development head to
apply this authentication-only package.

## Qualification

- 671 local tests pass using isolated dummy database settings. Migration/model
  fixture ordering was corrected after two initial failures; the complete final
  suite passes. Dedicated migration/model checks pass separately.
- 666 isolated native-host tests pass. Five SQLite 3.34.1 migration cases are
  deselected using four node selectors (one parameterised). All pass locally;
  the actual MySQL upgrade is separately checked during activation.
- Chrome virtual-authenticator qualification covers mailbox onboarding, setup-only
  case refusal, user-verified registration, subsequent passkey sign-in and the
  mobile account layout. It uses synthetic SQLite data and intercepted mail.
- Hosted qualification has no production DB access. It verifies unchanged
  unrelated application files against the installed source manifest.

## Executed activation and acceptance

The first pre-migration remote attempt terminated without useful diagnostics
while computing the broad table fingerprint; only source/configuration backup
files had been written. Before resuming the old application, source hashes,
schema, absence of the new purpose column and absence of a policy activation
event were verified. The four Operations services and old gateway were then
resumed on the confirmed pre-migration policy. The temporary SQL user was removed.
No DDL or authentication invalidation had occurred. The comparison was bounded
to the affected authentication, CRM, portal and registration tables for the retry;
ingestion payload BLOBs are outside that fingerprint comparison.

The successful retry pauses the public Alert Desk gateway before stopping the
four Operations services. It verifies and backs up seven affected authentication/
version tables, source and configuration, then applies the target migration.
All 37 selected table fingerprints match, omitting only the explicitly changed
authentication proof fields. All 80 original table counts match except the
intentional login-token deletion and authentication-audit append. Existing audit
rows remain intact and exactly one new policy activation event is present.

450 installed source/document hashes and unchanged environment/Supervisor bytes
are verified. All four required Operations services run and health is 200;
intentionally inactive duplicate portal/cleanup remain stopped. The database
retains 612 declarations and 85 invitation drafts. Preflight and activation find
no registered production passkeys; both existing access grants require setup.
The public gateway verifies 38 packaged source hashes, retains private
configuration and runs with health 200. No Nginx/firewall or public Connect
registration process update is needed for this package.

A source-bound, SSL-required temporary migration user had only schema SELECT,
session-table ALTER/UPDATE, the required proof-table UPDATE/DELETE, audit INSERT
and Alembic-marker DML. It was removed after each attempt. Runtime grants remain
DML-only. Its credentials were never written to runtime configuration or output.

Actual HTTPS checks confirm passkey-only login/version/footer and protected case,
original-data and staff recovery boundaries. Retired consume/scope/exchange
commands reject synthetic requests with 403; the retired magic request gives
neutral passkey guidance and sends no mail. The absent scan-entry route returns
404. Read-only installed Operations rendering verifies Restore access, reason,
Resend setup invitation and Reset access and send invitation. Staff HTTP access
still requires sign-in. A verification harness initially used a mismatched payload
key; this was corrected and the final read-only checks pass. No customer/business
record, invoice, Hub/NMVS write or external email was created by acceptance.
Human production onboarding remains for the owner to exercise.

## Recovery and evidence

Protected retry backup:
`/var/lib/jelastic/vcs/smvs-operations-current/backups/passkey-onboarding-45074a7c5bab-retry`.
The initial source-only backup is the adjacent directory without `-retry`.
The retry includes verified gzip SQL for the seven affected tables with SHA-256
`02d17d3e2135690a228ead5943bda9e2317006cecd95426f9cee260f6e5d9481`.
This is backup readability verification, not a qualified restore rehearsal.

After policy migration starts, a failed activation must keep participant access
stopped for forward repair. Never restore old authentication proofs or activate
the earlier mailbox-authentication build. The populated-store migration downgrade
refuses reversal. The saved older gateway release is evidence, not an approved
authentication rollback target after the policy switch.

Private scripts/results, first-attempt recovery evidence and synthetic browser
screenshots are retained under ignored `tmp/passkey-prod-2026-11-30`. Five-year
retention, manipulation-resistant archives and isolated restore qualification
remain open under CHG-003; this deployment does not claim their validation.
