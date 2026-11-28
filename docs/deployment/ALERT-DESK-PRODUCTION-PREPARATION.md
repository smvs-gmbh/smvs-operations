# Alert Desk production preparation — 2026-11-28

CHG-034 historical preparation record. **Subsequent CHG-035 production activation
is complete**; see [executed rollout](ALERT-DESK-PRODUCTION-2026-11-28.md).
The preparation observations below describe the earlier staged state.
Production remains on Operations schema 0054 and its existing source. The new
production boundary is committed in development; it is not installed into the
running Operations source/configuration. No live findings, participant accounts, invitations
or email were created. No TEST identities or keys were installed into PROD.

## Completed

- Candidate `f563afe708766817f02026f343e0debe794bafe1`: 641 development tests pass,
  one existing TestClient deprecation warning. Ruff checks pass. A later template
  compatibility delta adds `is_production`; all 12 mail tests pass after that delta.
- Dedicated, source-allow-listed participant mount reuses private TLS 8443 with an
  independent bearer. Default-off production gate, strict private HTTPS/CA and
  explicit trusted-edge source configuration are implemented. Source-specific
  admission and eligible-only shared mail budgeting cover the demonstrated
  single-source/unknown-email SR28-03 paths; distributed abuse remains a risk.
- Gateway-only archive: 32 hashed source/assets files, without backend modules,
  database or mail dependencies. The shared template-command schema no longer
  imports the database service. Local package smoke explicitly blocks backend
  imports. Staged package on Connect passes a separate isolated production-mode
  ASGI smoke with mocked backend transport, six page/assets routes and template
  commands. It is not a running or publicly routed service.
- Real Connect→Operations certificate/hostname verification succeeds using the
  existing registration CA. The unmounted participant path returns 404 when
  authenticated with the existing registration credential. This proves the
  existing TLS path, not an activated participant API or real sign-in flow.
- Existing 399 Operations manifest files verified before source/config backup.
  Protected backup is retained on Operations; the backup archive contains private
  settings and must not be published or copied into web roots.
- Consistent full `smvs_operations` database backup completed on the DB node:
  494,004,996 compressed bytes; checksum rechecked and gzip integrity verified
  (2,569,815,322 decoded bytes). **No restore rehearsal performed.** These checks
  do not imply successful restoration. Other schemas were not backed up or altered
  by this operation; native backup helper uses its existing backup identity.

Private backup locations and checksums, staged source/package versions and
secret-free observations are recorded in the
[evidence summary](../validation/evidence/production-boundary-preparation-2026-11-28.json).
Staged gateway packages include FastAPI 0.165.0 and Python from the Connect node;
they differ from the development environment. Only the isolated package smoke
has run in that minimal venv. Do not describe the full 641-test run as a hosted
PROD execution. Existing runtime services/dependencies were not replaced.

## Required next step: shared SendGrid template

The existing configured Template ID is retained. An authenticated template-read
request returned **403**; active HTML/text and corporate layout therefore could
not be inspected or changed through the available key. No privileges were
expanded and no message was sent. The reason for provider denial was not
independently established.

Update TEST-only notices in the existing template using the supplied production
flag, preserving the current corporate layout and the Template ID:

```handlebars
{{#unless is_production}}
Existing TEST-only notice
{{/unless}}
```

Shared footer:

```handlebars
{{#if is_production}}
This message relates to SMVS Alert Desk.
{{else}}
This message relates to the SMVS TEST environment.
{{/if}}
Invitations and verification codes are personal; do not forward them.
```

Older TEST code omits `is_production` and retains TEST notices. Production supplies
`true` and omits TEST subject/sender labels. The new HTML/text examples in
[deployment inputs](../../deploy/alert-desk-production/README.md) illustrate this
logic; they do not reproduce or replace the uninspected corporate layout.
Confirm both previews and retain the active version/previous template for rollback.
Twilio documents [if/else and unless support](https://www.twilio.com/docs/sendgrid/for-developers/sending-email/using-handlebars).

## Remaining installation work

Confirm template compatibility and the deliberately approved production mail
configuration/recipient list. Then complete protected-source installation,
reviewed recovery decision and additive migration 0054→0058 with a temporary
schema-scoped identity; preserve all business data and existing credentials.
Install private API/gateway settings and proxy routes, syntax-check before reload,
and record source/schema and health/role/session checks before declaring rollout.
No migration identity has been created in this preparation and no schema changed.

Keep the existing registration API/mail path intact. Do not enable synthetic
workspaces or import TEST contacts/passkeys into PROD. VerifyIt is a legitimate
additional database consumer; its PROD node/IP/direct connection still need
confirmation before replacing broad DB allowances. Selected source-to-primary
Connect denies remain only a partial network-hardening result, as CHG-033 records.


## Existing SendGrid access reuse authorised — 2026-11-28

The owner explicitly authorises the same SendGrid API access for production.
The existing configured key, verified sender `alerts@smvs-gmbh.ch` and Template ID
are retained in an owner-only **staged** mail configuration on Operations. This
supersedes the earlier statement about not copying TEST keys only for this
expressly authorised SendGrid service credential; participant session/passkey,
private participant API and registration credentials are not reused or copied.
The SendGrid credential is not placed on Connect or in Git.

The recipient allow-list remains empty in the staged file, so no participant
mail is enabled by this preparation. Existing live settings/services are not
changed. Local configuration validation uses a synthetic address without network
mail delivery. A fresh authenticated template GET still returns HTTP 403; it
neither proves mail-send failure nor establishes the provider's reason for denial.
Do not broaden key permissions or overwrite the uninspected corporate template.
Template adaptation confirmation, deliberate live-recipient configuration,
migration and application activation remain pending. No mail was sent.

[Secret-free configuration evidence](../validation/evidence/production-sendgrid-reuse-2026-11-28.json).
