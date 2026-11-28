# SAR-001 — Security Assessment Report

| Attribute | Value |
| --- | --- |
| Document ID | SAR-001 |
| Title | Security Assessment — Operations, Connect and Alert Desk |
| Version | 0.3 |
| Status | Draft — review and risk disposition pending |
| Classification | Internal — security-sensitive |
| Owner | SMVS GmbH |
| Prepared by | SMVS Operations project |
| Reviewers / Approver | To be assigned by SMVS |
| Assessment date | 2026-11-28, Europe/Zurich |
| Reviewed application | Original TEST: `511caf4bdaf91ee83eebb116f193bb4638938cab`; subsequent PROD: `8951969bdcf576185a9950c899eafab886abcf18` |
| TEST schema | `0058_alert_desk_attachments` |
| Change record | CHG-032–035; scoped execution and open firewall action |

## Revision history

| Version | Date | Description |
| --- | --- | --- |
| 0.3 | 2026-11-28 | Record executed production rollout, bounded public/private checks, patched certifi and remaining ProxySQL reachability. No complete penetration-test or formal approval claim. |
| 0.2 | 2026-11-28 | Add a separate read-only production preflight, verified firewall reachability and SR28-08; retain the original TEST assessment and its scope. No deployment or remediation performed. |
| 0.1 | 2026-11-28 | Establish the English QA assessment from the initial security review; add the owner's production architecture clarification and environment-specific applicability. No new attack execution or remediation is implied by this revision. |

## Production preflight addendum — 2026-11-28

After version 0.1, the owner authorised production rollout preparation and firewall
review. A subsequent bounded, read-only inspection verified installed versions,
permissions, running firewall rules, six public HTTP routes and selected TCP
connections. This **supersedes the earlier unverified architecture assumptions
only for the observations explicitly recorded in the addendum**; original TEST
probe evidence remains unchanged.

**SR28-08 (P1): both Connect nodes can establish TCP connections to the separate
production database on 3306.** The database firewall permits that port from all
IPv4 sources. No database login or data access from Connect was attempted or
proven. Existing additional database peers must be identified before restricting
this rule. A local MySQL listener on Connect also needs inventory.

Operations runtime grants are SELECT/INSERT/UPDATE/DELETE, unlike the TEST ALL
PRIVILEGES finding. Its installed certifi is 2026.10.23, above the patched floor
identified in SR28-05; this is not a full PROD package audit. Public Connect
registration is operational; `/alerts` remains 404. No public participant rollout,
configuration change or remediation has taken place. Current participant code
requires explicit split-node production support before activation.

Subsequent owner-applied firewall changes were independently checked at
2026-11-28 12:24 UTC: both Connect-to-primary-DB connection attempts fail,
Operations database access succeeds, and NGINX 5000/25 allowances are removed.
SR28-08 is partially mitigated for these paths; other database nodes and final
allow-lists remain open. VerifyIt must retain access and has not yet been tested.
See [post-change evidence](evidence/production-firewall-verification-2026-11-28.json).

See the [production preflight and firewall change specification](../deployment/PRODUCTION-PREFLIGHT-2026-11-28.md)
and [bounded-check evidence](evidence/production-preflight-2026-11-28.json).
Statements below that production was not inspected describe the **original v0.1
assessment**, not these later, separately scoped observations.

Development-side production boundary and SR28-03 hardening are now tracked under
CHG-034. The minimal gateway is privately staged, with isolated package checks;
no public participant release, Operations schema migration or finding closure is
implied. See [production preparation](../deployment/ALERT-DESK-PRODUCTION-PREPARATION.md)
for source/dependency differences, verified backups and the pending shared
SendGrid-template prerequisite. Existing TEST source has not been updated by this
production preparation.

## Production execution addendum — CHG-035

The owner confirms the shared email template adaptation and production rollout
is executed at `8951969`, schema 0058, with existing staff authentication,
registration flow and original records preserved. Public Connect `/alerts` is
active. Candidate tests: 641 DEV passes; final hosted isolated execution has 637
passes/four explicit historical SQLite 3.34.1 downgrade exclusions. Native MySQL
forward migration and data preservation passed. The temporary migration identity
is removed and the runtime still has DML-only privileges.

Public checks confirm login/assets, canonical HTTPS redirect and CSP; staff/docs/
configuration paths and unauthenticated cases remain unavailable. Missing/foreign
Origin, wrong Host and invalid sign-in token are refused. Unknown reserved-domain
email gets the neutral response without a session. Private TLS checks enforce
independent registration/participant bearer boundaries. No real participant
account, invitation, passkey or finding was seeded; actual production browser/
role/mail-delivery acceptance remains open. A SendGrid sandbox API request returns
200 without delivery; template rendering is not verified by that mode.

**SR28-08 remains P1/partially mitigated.** Both Connect nodes are now denied TCP
3306 to both MySQL nodes `.111` and `.112`. Both can still establish TCP 3306 to
ProxySQL **220547 / `10.100.36.113`** and **220548 / `10.100.36.114`**. Thus the
intended database network boundary remains incomplete. No DB authentication/query
through these paths was attempted or demonstrated. Apply the same source-specific
Connect denies to the ProxySQL incoming rules, preserving VerifyIt/cluster/
provider paths, then repeat the source tests. Other ports, aliases/IPv6 and
complete source allow-lists are not proven closed by these bounded tests.

**SR28-03:** demonstrated one-source process-budget and unknown-email shared-mail
budget exhaustion paths are hardened in deployed source. Distributed load,
shared-NAT effects and targeted-account throttling are residual concerns; no live
DoS exhaustion test or blanket availability assurance is asserted.

**SR28-05:** certifi is now 2026.11.20 in DEV and the deployed Operations/gateway
runtimes, above the identified patched floor. This addresses that specific
package finding, not a new complete vulnerability audit or formal risk sign-off.
Other original findings remain open unless independently dispositioned; TEST
was not upgraded by this PROD rollout and its original evidence is historical.

See [executed deployment, source/schema, backup and rollback](../deployment/ALERT-DESK-PRODUCTION-2026-11-28.md)
and [secret-free production evidence](evidence/production-rollout-2026-11-28.json).
Fresh backup checksum/gzip verification is recorded separately from the unperformed
restore rehearsal. Production remains an owner-controlled release with the initial
two-address mail allow-list. These checks do not constitute QMS approval or a
complete independent penetration test.

## 1. Purpose and conclusion

This report records a targeted initial assessment using code review, low-risk live
TEST probes and isolated attack simulations. It is supporting evidence for
[VP-001](../VP-001%20Validation%20Plan.md), [RA-001](RA-001.md) and
[RTM-001](RTM-001.md). It is not a complete independent penetration test, an
approved QMS baseline, production security approval or acceptance of residual risk.

**No unauthorised access to another party's alerts, files, user administration or
private configuration files was demonstrated by the executed checks.** Effective
access controls were observed. Availability and defence-in-depth weaknesses also
remain. Passing the selected tests does not establish complete security.

The owner subsequently clarified that production has separate Jelastic
environments for Connect, Operations and the database, with no public IP on
Operations or the database. Consequently, **Connect is the primary internet-facing
entry point in the described production architecture**. The shared-host TEST
finding must not be presented as a proven production weakness.

## 2. Environment and trust boundaries

### 2.1 Production: owner-reported architecture

The following model was confirmed by the owner on 2026-11-28; it was not
independently re-tested in production during this assessment.

```mermaid
flowchart LR
    Internet --> Connect["Connect environment: public edge and relay"]
    Connect -->|"Allow-listed, authenticated private API"| Operations["Operations environment: no public IP"]
    Operations -->|"Restricted database connection"| Database["Database environment: no public IP"]
    Staff["Authorised private administration path"] --> Operations
```

| Boundary | Assessment basis | Security implication / required confirmation |
| --- | --- | --- |
| Internet → Connect | Owner confirmation; existing deployment documentation | Treat Connect's public routes, request handling, sessions where applicable, dependencies and secrets as the principal external attack surface. |
| Internet → Operations / database | Owner reports no public IP on either environment | Direct public access is reduced by the architecture. Confirm provider hostnames/shared load balancers, alternate routes and IPv6 do not create an unintended public path. No public IP alone is not proof that all provider routing is private. |
| Connect → Operations | The documented registration design uses two fixed, bounded private API commands over authenticated, verified TLS | Confirm source/port/method/path allow-lists and command-level authorisation. An authorised relay credential must not provide general CRM, staff-administration or arbitrary proxy access. |
| Connect → database | The documented Connect design has no database driver/model or database credentials | Verify direct database connectivity from Connect is denied as well. Separate Jelastic environments do not by themselves prove a private-network firewall restriction. |
| Operations → database | Separate private database environment | Verify TLS, least-privilege runtime access and a separate migration identity. Private placement reduces exposure but does not replace database authorisation. |
| Staff / administration → private services | Separate authorised administration path | A compromised workstation, VPN/administration access or stolen staff session remains a distinct risk even when Connect is the only intended public application entry. |

The historical [deployment overview](../deployment/STATUS-2026-11-10.md) and
[Connect deployment design](../../deploy/connect/README.md) describe a public
NGINX edge, a private Connect application node and separate Operations/database
environments. They support the design context; their dated observations are not
a fresh production configuration inspection.

The deployed registration relay (`app/connect`) and the TEST participant gateway
(`app/alert_desk`) are different components. Registration exposes a signed Tally
webhook and confirmation flow; the TEST Alert Desk additionally exposes participant
login, findings and attachments. Findings against the latter do not automatically
apply to the currently deployed production registration relay. Its documented
NGINX configuration already includes source-based request limits; no production
verification of their present effectiveness was performed here.

### 2.2 TEST and development: directly assessed scope

- Live public target: `https://node221862-env-1900268.jcloud.ik-server.com/alerts`.
- Private TEST Operations configuration, OS identities, database permissions,
  listeners and staff-login headers were inspected using the authorised connection.
- TEST has four supervised services sharing one OS identity and an owner-only
  runtime configuration file. Its database connection is separate, but the shared
  application-host arrangement differs from the production model above.
- Connect registration code, Operations authentication and participant login
  budgets were also exercised against isolated synthetic SQLite fixtures.
- Development dependencies and installed TEST dependencies were assessed separately.
  Production package versions were not examined.

## 3. Method, evidence and safe execution

1. Thirty initial public probes covered session/origin validation, known private
   paths, fixed return destinations, manipulated forwarding headers, duplicate
   JSON keys, overlong inputs and a traversal path. Two small unauthenticated body
   probes and two bounded authenticated runs containing seventeen requests followed.
2. Two dedicated MAH audit sessions were created through authorised TEST
   administration, limited to three minutes and subsequently revoked. These test
   authorisation after an authorised sign-in context; they do not demonstrate a
   real login bypass. Existing user sessions were preserved. The corresponding
   session/audit records remain retained.
3. Upload probes deliberately used invalid Base64, so no document could be stored.
   No business finding, existing role or file was changed; no external email was
   requested and no malware was used.
4. Potentially disruptive budget-exhaustion and privileged-account scenarios ran
   only in temporary synthetic fixtures. Email delivery was replaced by local
   memory. No new live administrator was created.
5. Forty-two selected existing tests for Connect, staff passkeys/roles, participant
   login, MAH scope and attachments passed. One existing Starlette TestClient
   deprecation warning was reported. These are supporting regression results,
   not formal acceptance of every attack scenario.
6. An isolated pip-audit installation assessed package names and versions:
   fifty development packages and fifty-five TEST packages. No source code,
   configuration, business data or secrets were sent to the advisory service;
   application dependencies were not updated.

No production attacks, port scan, brute-force attack, network load test or attacks
on VerifyIt, the hosting provider, NMVS, AMS or SendGrid were performed. This
assessment did not change application code or server configuration.

The [machine-readable evidence](evidence/security-review-2026-11-28.json) contains
no access tokens. Original probe observations remain unchanged; the production
architecture clarification is separately identified as owner-reported context.
Local simulation scripts and scanner output are retained in the ignored working
directory `tmp/security-review-2026-11-28`. Valid access tokens are not saved there.

## 4. Findings and production applicability

P1 means a recommended next hardening action, not a successful intrusion or an
accepted residual risk. P2 denotes lower-priority hardening. Preconditions and
actual environment determine priority at release review; no production defect is
established solely by a TEST or development observation.

| Finding | Priority / observed scope | Evidence and preconditions | Production applicability |
| --- | --- | --- | --- |
| SR28-01 — Shared OS identity and readable common secrets file | P1, TEST | All four TEST services have the effective UID owning `runtime.json`. Gateway code execution would be needed to exploit this; no RCE was demonstrated. | Do not transfer the shared-host finding to the separate production environments. Confirm Connect cannot read/mount backend secrets, backups or writable backend code. |
| SR28-02 — Runtime database account has schema-wide DDL rights | P1, TEST | Read-only inspection: ALL PRIVILEGES on the current TEST schema, without GRANT OPTION. No destructive SQL or SQL injection was attempted. | Production grants are unverified. Private database placement mitigates direct exposure but does not limit damage after backend compromise. |
| SR28-03 — Shared login budgets can exclude legitimate users | P1, Alert Desk implementation in isolated fixtures | Invalid requests or unknown addresses exhausted shared login budgets. No exhaustion was attempted against running TEST. | Relevant when this participant-login component is exposed. Not evidence of a defect in the distinct production registration relay or its deployed edge controls. |
| SR28-04 — Privileged user creation lacks fresh passkey proof | P1, Operations implementation in isolated fixtures | A seven-hour-old valid administrator session created another administrator. A stolen session and reachability of the private staff portal are prerequisites. | Applicable code must be checked against the actual production version. Not an anonymous attack or a demonstrated Connect-to-administrator path. |
| SR28-05 — Known certifi advisory in development | P1, development only | Development 2026.7.22 is affected; TEST 2026.11.20 is patched. No TLS interception was attempted. | No conclusion about production package versions. |
| SR28-06 — No explicit application limit for staff login challenges | P2, Operations code and isolated fixture | Twelve sequential unauthenticated challenges succeeded; no resource exhaustion or unlimited practical throughput was demonstrated. | Assess with the private staff-access boundary and actual upstream controls; production controls were not re-tested. |
| SR28-07 — Missing protective headers on private staff login | P2, TEST loopback endpoint | CSP, X-Frame-Options and nosniff absent on the observed login response. No XSS/clickjacking exploit demonstrated. | Production proxy/header configuration is unverified; do not assume identical responses. |

### SR28-01 — Containing a gateway compromise

`deploy/alert-desk-test/run_service.py:10–26` reads a common configuration file and
then filters values passed to gateway/SMTP. File mode 0600 and directory mode 0700
are appropriate owner-only permissions. However, **all four TEST services run as
that owner**. A compromised gateway process could therefore read the common file
or change other owner-writable service code. Separate Python processes do not
provide an OS security boundary.

Only identities, permissions and the launcher were inspected; no secrets were
exfiltrated from a gateway. `/proc/.../environ` was not used to prove absence of
in-memory secrets: values set after process startup are not reliably represented.

**Action:** In shared-host arrangements, separate UIDs/containers and role-specific
configuration. Give the public service no filesystem access to backend secrets,
backups, mailboxes or writable backend code. For production, first verify the
existing environment separation rather than assuming this TEST co-location exists.

**Acceptance:** A process under the public service identity cannot read or change
non-secret sentinel files in private backend locations, use shared mounts to reach
backend secrets, or control backend processes. Do not copy real secrets for testing.

### SR28-02 — Excessive database privileges

Read-only `SHOW GRANTS FOR CURRENT_USER` confirmed ALL PRIVILEGES on the TEST
`smvs_operations.*` schema. Backend compromise or a SQL injection found elsewhere
could consequently enable schema changes/deletion. Neither precondition was
established. No global administrative GRANT OPTION was observed.

The observed database connection used TLSv1.3; CA trust and certificate pinning
were configured, with legacy-certificate mode enabled. No TLS bypass was inferred.

**Action:** Use a distinct migration identity with DDL rights; restrict runtime to
necessary data operations. Assess actual production grants separately. The audit
did not revoke permissions because the deployment process currently uses them.

**Acceptance:** Migration remains functional with its dedicated identity; runtime
cannot change schemas while required business actions still work. Verify grants
first; destructive negative checks require an explicitly disposable test table.

### SR28-03 — Shared budgets as a denial mechanism

`app/alert_desk/web.py:156–165` counts all POSTs in one process-wide window before
route, session or origin validation. In an isolated fixture, **120 invalid POSTs to
a nonexistent route** caused another client's normal passkey start to receive 429.

`participant_auth.py:271–279` also consumes the global Magic Link budget before
checking recipient eligibility. **Sixty different unknown test addresses** prevented
local delivery to an eligible recipient. The response stayed neutral; delivery
recovered after the window expired. This is an availability weakness, not account
takeover or address disclosure. Both scenarios were isolated; no live outage was
created.

**Action:** Use layered, fair limits at a trusted edge and per account/session;
separate authentication and business-action budgets. Invalid routes must not spend
another user's login allowance. Retain a global protective ceiling. Do not derive
identity from untrusted X-Forwarded-For; account for shared NAT users.

**Acceptance:** An abusive client is limited while another eligible client can
still sign in. Neutral responses and cross-worker protection remain effective.
For production Connect, assess its actual routes and existing edge limits separately.

### SR28-04 — Missing step-up for user administration

Staff backup-passkey creation requires recent proof. In contrast,
`app/portal/auth_routes.py:285–304` requires only a valid administrator session
and matching form origin for user creation. In the fixture, a seven-hour-old
session created a new Admin/NMVO account with an invitation opportunity, whereas
the same session received 403 for backup-passkey creation.

This is **not an anonymous role bypass**. An attacker must already possess a
valid administrator session and reach the private portal. The scenario could turn
temporary session theft into longer-lived access. No live administrator was created.

**Action:** Require renewed passkey proof or a short server-enforced freshness
window for user creation, role changes, reactivation and invitation administration.
Agree suitable idle expiry and security-event recording. A private production
network remains a useful additional control, not a substitute for session safeguards.

**Acceptance:** An old session can perform ordinary permitted reads, but critical
administrative changes require fresh proof. Verify actual signature, origin and
user verification; client timestamps alone are insufficient.

### SR28-05 — Development dependency advisory

Development has `certifi 2026.7.22`. pip-audit reported the same entry twice:
**one distinct advisory**, PYSEC-2026-4320 / GHSA-6q48-6c7w-9gw2. The issue affects
the TLS trust store. Exploitation would additionally require the relevant compromised
CA keys and an on-path network position. No interception was performed.

TEST uses **2026.11.20** and is patched for this advisory. No known advisory was
reported among its fifty-five assessed packages. This does not cover unknown
vulnerabilities or unexamined production versions.

**Action:** Update development to at least 2026.10.19 and maintain reproducible,
reviewed dependency versions. Test that change separately.
[Project advisory](https://github.com/certifi/python-certifi/security/advisories/GHSA-6q48-6c7w-9gw2),
[GitHub advisory record](https://github.com/advisories/GHSA-6q48-6c7w-9gw2).

**Acceptance:** Re-run the dependency check for each applicable runtime and verify
required outbound TLS connections without weakening certificate validation.

### SR28-06/07 — Additional staff hardening

Twelve sequential anonymous staff challenges were accepted in the isolated fixture;
the handler contains no explicit rate limit. This does not demonstrate unlimited
practical throughput or an executed DoS. The staff portal has a private-access
boundary. Add shared challenge limits and verify them across multiple workers.

Private TEST login returns no-store/no-referrer, but no CSP, X-Frame-Options or
X-Content-Type-Options. Add appropriate global headers and test compatibility with
existing scripts/styles. No XSS or clickjacking exploit was demonstrated. Attachments
already have forced downloads and nosniff; absent antivirus scanning remains a
known file-handling risk, not a demonstrated server execution path.

**Acceptance:** Repeated challenges are limited without blocking another eligible
staff member, and staff responses have the agreed protective headers. Confirm
actual target-environment responses rather than relying on configuration files alone.

## 5. Effective controls and rejected hypothesis

- Public TEST staff/configuration paths, traversal, invalid cookies and unauthorised
  case/file calls were denied. An authorised MAH can open its allowed A3 but not
  an A24 without the required access basis.
- Foreign/missing Origin, invalid input and duplicate JSON keys were rejected;
  no external return destination or permissive CORS policy was accepted.
- API, staff portal, gateway and capture SMTP listen on loopback. Only the
  participant path is publicly proxied. Public CSP, frame protection, nosniff,
  no-referrer, no-store and HSTS were observed. Some headers are duplicated by
  edge and application; reconcile conflicting frame-header values during hardening.
- Connect code requires a valid HMAC signature and fixed backend targets; selected
  tests cover boundaries and uncertain persistence. No live production Tally webhook
  was tested and no registration was sent.
- `LimitRequestBody 32768` initially suggested blocked uploads. This was **not
  confirmed**: authenticated 40-KiB invalid-file probes reached file validation
  (422), and a body above 7 MiB received JSON-413 on the public path. No 32-KiB
  upload defect is claimed. A single proxy configuration value does not establish
  the effective limit. No valid document was uploaded to TEST.

## 6. Production applicability checks and follow-up

The following are **proposed verification activities, not executed production
results**. Agree authorised targets, timing and acceptance before live production
checks. Reuse safe fixtures and avoid operational email or destructive commands.

| Check | Objective | Expected evidence |
| --- | --- | --- |
| PRD-01 — Exposure inventory | Confirm Connect is the sole intended public application entry; check Operations/database aliases, provider routing and IPv6 | Reviewed endpoint/routing inventory and denied unintended paths. |
| PRD-02 — Connect-to-Operations boundary | Confirm only intended API source, port, methods, paths and commands are reachable | Private allow-list, authenticated TLS checks and refused out-of-scope commands; no general staff/CRM access through the relay. |
| PRD-03 — Database separation | Deny direct Connect-to-database access; restrict Operations runtime rights | Network-rule evidence, reviewed grants and distinct migration identity. |
| PRD-04 — Public-service containment | Verify Connect cannot access backend secrets, files or process controls | Environment/UID/mount and secret-provisioning evidence; safe sentinel checks where applicable. |
| PRD-05 — Component-specific authentication | Assess deployed versions, login budgets where present, private staff step-up and session policy | Version inventory, scoped simulations and fresh-proof negative tests. |
| PRD-06 — Hardening and recovery | Review dependency versions, effective headers, monitoring and protected recovery | Target-specific checks, alerting and recovery evidence; no assumption based on the TEST package list. |

Recommended sequence: confirm the production boundary first; address shared-host
TEST containment and reviewed database rights as applicable; harden participant
login fairness and staff step-up; update development dependencies and complete
staff header/challenge/session controls. Repeat the relevant simulations after
remediation. Consider an independent penetration test before broader live-data use.

## 7. QA disposition and limitations

All seven finding IDs remain open for review, remediation planning or explicit
risk disposition. Neither the architecture clarification nor positive test results
close a finding. Production applicability is unverified unless separately evidenced.
Risk acceptance and formal approval must be recorded by SMVS; this report does not
supply either. P1/P2 priorities do not replace the RA-001 severity/likelihood method.

No code, server configuration or application dependency was changed by the
assessment or this documentation revision. No fix was deployed. The two short-lived
TEST audit sessions were revoked and their audit events retained. PROD was not
attacked or changed. This internal report is not automatically published externally.

Not fully assessed: provider/VPN platform, OS packages, complete Git/secret history,
backup encryption and restore, every route/role/data combination, third-party
interfaces, network TLS attacks and active malware. These limitations are not findings.

Related QA records: [risk assessment](RA-001.md), [traceability](RTM-001.md),
[change register](CHANGE-REGISTER.md), [validation plan](../VP-001%20Validation%20Plan.md).
