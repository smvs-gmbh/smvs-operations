# Alert Desk production boundary

CHG-034. Dedicated participant relay on Connect; the private API is mounted on
Operations' existing verified HTTPS registration listener at
`https://10.100.32.195:8443/v1/alert-desk`. No new public/private listener port is
required. This directory contains deployment inputs, not evidence of activation.

## Boundaries

- Keep `ENVIRONMENT=production` and staff authentication enabled. The new
  `ALERT_DESK_PRODUCTION_ENABLED` flag defaults to false. TEST enablement cannot
  enable production. Existing synthetic launchers remain development/TEST-only.
- The registration API retains its source-IP checks and dedicated credential.
  The participant mount retains the same socket-source allow-list and requires
  an **independent** participant bearer; it grants no registration commands.
  Request forwarding headers cannot change the allowed backend socket source.
- The participant gateway connects only to a canonical RFC1918 HTTPS endpoint,
  exact `/v1/alert-desk` mount, with a configured CA and hostname verification.
  Environment proxy configuration is ignored. Do not disable TLS verification.
- NGINX must overwrite `X-Real-IP` with `$remote_addr`; Apache must accept only
  the trusted NGINX node and local administration. Uvicorn accepts loopback only,
  with proxy-header interpretation disabled. Production requires this explicit
  edge trust. Arbitrary direct peers and malformed/missing edge IPs are refused.
- The gateway package contains no models, database client, mail key or source
  integration configuration. The launcher accepts only the eight explicit JSON
  keys and clears ambient credentials. Same-UID host compromise can still access
  other files owned by that account; this is not OS-level process isolation.
- POST admission is per verified source, with bounded in-memory state; unknown
  email addresses do not consume the shared, persistent email-delivery quota.
  Account limits, generic responses and the shared eligible-delivery cap remain.
  Distributed denial of service and account-targeted mail throttling remain risks.

## Prepare and verify the release

1. Run appropriate tests and commit the source. Build with:

   ```sh
   python3 deploy/alert-desk-production/build_gateway.py COMMIT /private/path/gateway.tar.gz
   ```

   `RELEASE.json` retains the resolved commit and SHA-256 of each packaged file.
   The builder includes only fixed Python modules, participant assets and shared
   CSS. Check archive members and import/render it in isolation before transfer.
2. Back up current Operations source, config and database consistently. Retain a
   verified recovery plan. Review additive migrations 0055–0058 and apply using a
   separate temporary schema-scoped migration identity. Do not change VerifyIt or
   other schemas. Reconcile original tables and schema after migration.
3. Install committed Operations and minimal Connect participant packages into
   isolated release locations. Preserve the registration relay and its configs.
   Build a separate gateway venv using the packaged requirements, then record the
   installed package versions. Do not copy TEST database contents, credentials,
   synthetic contacts or passkeys to production.
4. Generate a new random participant secret privately. Put it in the owner-only
   gateway JSON and private Operations service configuration, never Git/argv/logs.
   Give the gateway only its own bearer and the **public CA certificate**; no
   private TLS key, database or SendGrid credential belongs on Connect.
5. Configure Operations portal and registration API with:

   ```text
   ENVIRONMENT=production
   ALERT_DESK_PRODUCTION_ENABLED=true
   ALERT_DESK_PUBLIC_ORIGIN=https://connect.smvs-gmbh.ch
   ALERT_DESK_PRIVATE_ORIGIN=https://10.100.32.195:8443/v1/alert-desk
   ALERT_DESK_PRIVATE_CA=/absolute/path/to/registration-ca.pem
   ALERT_DESK_TRUST_EDGE_IP=true
   ALERT_DESK_PILOT_SECRET=<independent private random value>
   ```

   Preserve all existing private API source, TLS, registration and staff settings.
   Do not use the TEST launcher to start production services. Restart only the
   affected processes after readiness checks; preserve worker/outbox state.
6. Install the owner-only gateway JSON based on `gateway-config.example.json`.
   Start the loopback 8014 gateway using the separately supervised launcher.
   Keep public NGINX routes unavailable during private checks. Confirm valid TLS,
   source denials, bearer separation and bounded unauthenticated behaviour.
7. Merge the Apache participant proxy **before** its existing catch-all rule.
   Add the NGINX zones, participant include and locations while retaining current
   registration routes, ACME, canonical-host checks, header overwrites and TLS.
   Run Apache and NGINX configuration checks before reload. Registration retains
   its 128 KiB cap; participant uploads retain a 7 MiB JSON transport cap and 5 MiB
   decoded-file cap. Existing participant auth routes have a 32 KiB edge cap.
8. Verify cookie/Origin/Host behaviour, source/organisation/role-scoped access,
   existing registration health, untouched staff passkeys and original-table
   fingerprints. Do not send live test mail or change findings automatically.
   Confirm provider aliases, peer restrictions and the chosen public route.

## Mail activation

Production never falls back to the TEST capture SMTP server. Enable SendGrid only
with explicit production enablement, a verified sender, the existing dynamic
Template ID, private API key and a comma-separated approved-recipient list.
Unlisted recipients are refused. Keep participant mail credentials on Operations.
An empty recipient list disables all participant sending; it does not mean all.

```text
ALERT_DESK_MAIL_MODE=sendgrid
ALERT_DESK_MAIL_FROM=alerts@smvs-gmbh.ch
ALERT_DESK_SENDGRID_API_KEY=<private value>
ALERT_DESK_SENDGRID_TEMPLATE_ID=<existing dynamic template ID>
ALERT_DESK_MAIL_RECIPIENTS=<explicitly approved addresses>
```

The same template receives `subject`, `message_text`, `links`, `brand_logo_url`,
`environment`, `is_test` and `is_production`. Use `{{#unless is_production}}…TEST notice…{{/unless}}`
for a TEST notice. Older TEST senders omit this field and therefore retain the
TEST notice. Prepared HTML/plain-text variants in this directory illustrate the
change; keep the existing Template ID and preserve any approved corporate layout.
Do not leave a hard-coded TEST warning in production. `{{label}}` must be
inside `<a href="{{url}}">` within the links loop. Production omits the TEST
sender name and subject prefix. Click/open tracking stays disabled. Durable
attempt records are required before delivery, and no automatic provider retry is
introduced. Template compatibility and sender/key configuration must be checked
before actual invitations. Configuration examples do not send anything.

## Rollback and open checks

Disable public `/alerts` locations first to contain participant exposure. Restore
prior gateway/proxy/source configuration and restart only affected services after
configuration checks. Keep the registration routes operational. Disable the
production flag and remove participant configuration from the API if necessary.
Do not downgrade/drop populated evidence or authentication tables as a routine
rollback. Preserve new records and use the reviewed recovery plan for any schema
issue. A process stop does not reverse an earlier disclosure.

The Connect→primary DB source denies are independently verified under CHG-033.
The final DB allow-list must also retain VerifyIt, required cluster/ProxySQL,
backup and monitoring sources. Other DB nodes, native IPv6/provider aliases,
post-activation mail/passkey and real role acceptance remain installation checks.
Known staff step-up/rate-limit findings from SAR-001 remain open; these source
changes do not claim to close every security finding or approve a QMS baseline.
