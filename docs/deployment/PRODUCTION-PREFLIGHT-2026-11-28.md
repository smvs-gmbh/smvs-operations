# Production release preflight — 2026-11-28

Historical preflight. Subsequent [CHG-035 production rollout](ALERT-DESK-PRODUCTION-2026-11-28.md) is installed; the staged/not-deployed observations below describe the earlier inspection.
Change record: CHG-033. Supporting evidence for SAR-001; draft, not release approval.

## Authorised scope and installed baseline

The owner requests the current Operations and Connect versions on PROD followed by
security tests, and supplies the Connect firewall configuration for review.
The production inspection below is read-only apart from ordinary connection/log
side effects. No services were stopped and no database, mail, configuration or
firewall changes were made. TEST identities, passkeys and SendGrid secrets were
not copied to PROD.

Operations reports source `9c04152ec605ffa04d3311ca8dc7fd901e4b71ee`, schema
`0054_crm_contact_links`. Its HTTPS portal, scheduler, registration API and mail
worker are running; the duplicate HTTP portal and cleanup service are stopped.
The existing Connect registration relay is running. The local candidate is
`1a101ed` (application source unchanged since `511caf4`), schema
`0058_alert_desk_attachments`. Local committed-source archives were prepared for
Operations and the existing minimal Connect registration package; they have not
been transferred or activated. The registration archive does not contain a
production Alert Desk gateway deployment.

## Direct observations

| Check | Result | Interpretation |
| --- | --- | --- |
| Public Connect TCP 22/80/443 | Connections established | SSH and web listeners are reachable from the external assessment point. |
| Public TCP 21/25/5000/7979/3306/33060 | Connection refused | No successful connection at that time; this does not prove no other public or provider route exists. |
| Connect edge → database TCP 3306 | Connection established | Unnecessary database network reachability from the public edge. No database login attempted. |
| Connect application → database TCP 3306 | Connection established | Registration relay does not need a direct database path. No database login attempted. |
| Connect application → Operations TCP 8443 | Connection established | Expected existing registration private API transport path. |
| Connect edge → Operations TCP 8443 | Connection failed | Negative reachability check from this source; application authentication was not exercised. |
| Database inbound firewall | TCP and UDP 3306 allowed from `0.0.0.0/0` | Broad IPv4 source rule confirmed from the running provider-managed ruleset. |
| Connect application listeners | `mysqld`, TCP 3306 and 33060 | Unexpected local database service; its purpose and data were not inspected. Do not equate this with public access. |
| Database current client peers | Operations plus `.112`, `.113`, `.114` in `10.100.36.0/24` | Identify possible database cluster/replication clients before tightening rules. |
| Operations database runtime grants | SELECT, INSERT, UPDATE, DELETE | No schema DDL privilege; use a separate migration identity. |
| Operations installed certifi | `2026.10.23` | At or above the previously identified patched floor `2026.10.19`; the DEV package finding is not confirmed here. This is not a complete PROD dependency audit. |
| Public `/` | 200, CSP/HSTS/nosniff present | Existing registration response retains useful security headers. |
| Public `/alerts`, `/docs`, `/openapi.json`, `/.env`, `/.git/config` | 404 | Selected non-public routes remain unavailable. No content disclosure observed. |

Raw firewall/listener and private configuration observations remain in the ignored,
owner-only local preflight directory. A secret-free
[evidence summary](../validation/evidence/production-preflight-2026-11-28.json)
records scope and results. Connection checks did not perform database queries or
credential guessing. No denial-of-service or exploit payloads ran against PROD.
The resolver returned an IPv4-mapped address through AF_INET6; this is **not**
evidence of a native AAAA record or of IPv6 exposure. Alternate hostnames and
native IPv6 remain unverified.

## Finding SR28-08 — Production database segmentation

Priority: **P1, defence in depth**. Confirmed network reachability, not a confirmed
SQL authentication bypass or data breach. Compromise of either Connect node
would provide a direct network path to the production database service, where
further database authentication would still be required. The intended relay
boundary should deny this path even if the relay currently has no DB credentials.

Close the broad database rule after identifying all legitimate Operations,
cluster/replication, monitoring, backup and provider administration sources.
Retest that Operations and required peers still connect, while **both** Connect
nodes cannot establish TCP 3306. Do not enable a new public participant surface
until this boundary and the new private API transport have been verified.

## Concrete firewall change specification

Apply persistent changes through the Jelastic firewall control plane, preserving
reserved provider infrastructure and established/related traffic. The available
SSH identity can read rules through `jem firewall list`, but its advertised sudo
permissions do not include a supported firewall rule-edit command. Do not replace
provider-managed nftables rules with an untracked transient shell change.

| Node / direction | Target configuration | Preconditions |
| --- | --- | --- |
| Database inbound 3306 | TCP only, explicit Operations `10.100.32.195/32` and individually validated required peers; remove all-source rule | First identify `.112/.113/.114` and backup/monitoring/provider paths; preserve cluster requirements. |
| Connect NGINX inbound | Public TCP 80/443; UDP 443 only if QUIC is deliberately retained; restrict SSH to validated administration/provider sources | Test a second management session before removing broad SSH; preserve ACME and platform rules. |
| Connect NGINX inbound 25/5000 | Remove unused public allowances | Neither has a public listener in this inspection. Confirm no planned workload depends on them. |
| Connect application inbound web | Allow the existing NGINX private source `10.100.37.96/32` on the actual upstream port, currently 80 | Check vhosts/health checks and provider ingress before replacing all-source web rules. |
| Connect application inbound 21/25/7979 and unused 443 | Remove unused allowances after inventory | SMTP mail delivery through an outbound HTTPS API does not require inbound SMTP. Preserve provider export/administration if actually required. |
| Connect application local MySQL | Identify the service owner and purpose; disable if unused | Do not stop or delete an unexplained database without checking dependencies/data. |
| Connect outbound | Deny direct database paths; progressively allow only required destinations/services | Inventory private API, DNS, time, updates, CA/ACME and provider dependencies before changing default allow to default deny. |

Removing a listener's unused ALLOW rule is useful hardening even where the
current public connection is refused. No screenshot or bounded port check alone
establishes the complete external attack surface.

## Application release prerequisites

The current Alert Desk is explicitly restricted to development or enabled TEST.
Its private API requires loopback access; participant mail delivery is TEST-only.
The hosted TEST launcher places services on one node, unlike production. Setting
PROD to `ENVIRONMENT=test` would bypass the intended boundary and is not an
acceptable deployment method.

A production implementation must provide:

1. Explicit production enablement without synthetic workspace access, retaining
   Operations production authentication and existing registration behaviour.
2. A minimal Connect participant gateway with no database/mail credentials, plus
   a fixed, source-allow-listed, authenticated private API over verified TLS to
   Operations. Participant API credentials must be independent of registration.
3. A deliberate production mail configuration and delivery activation decision;
   no automatic TEST-contact migration or unsolicited test invitations.
4. Verification of the known participant login-budget availability issue
   (SR28-03) before exposing that component publicly.
5. A reviewed schema 0054→0058 migration using a temporary deployment identity,
   protected consistent database/config/source backup and verified recovery path.
   Backups have not been created by this preflight and no restore claim is made.
6. Development tests and a committed release; staged installation, service health,
   existing registration/worker checks, installed source/schema evidence and
   controlled security checks after activation. Retain real CRM and source data.

The independent private Operations software refresh can be staged separately
from public participant activation. Its deployment still requires backup,
migration and compatibility checks; it has not happened in this preflight.
Stopping a process can contain an incident but cannot undo prior disclosure;
release prerequisites cannot be replaced by a promise to stop afterwards.


## Owner-applied firewall mitigation verified — 2026-11-28 12:24 UTC

The owner applied the two source-specific TCP 3306 DENY rules on the primary
MySQL node and disabled public Connect NGINX allowances for 5000 and 25.
Read-back confirms both DENY rules precede the retained general database ALLOW.
Independent new TCP connections from each Connect node to primary MySQL timed
out at four seconds; packet counters incremented on the corresponding DROP
rules. This verifies the selected path restriction, not all database exposure.

Operations successfully executed `SELECT 1` through its production database
configuration. Its portal, scheduler, registration API and mail worker remained
RUNNING without restart. Connect application → Operations TCP 8443 still connects;
Connect NGINX → that API still fails. Public registration root returns HTTP 200.
The NGINX ruleset no longer contains port 5000/25 allowances. No synthetic
registration, confirmation, invitation or email was sent, so complete workflow
success is not asserted.

The owner identified VerifyIt as another legitimate database consumer. Its PROD
source node/IP has been requested and direct VerifyIt access remains untested.
The retained general ALLOW after the two Connect denies has not been replaced
with an Operations-only rule. Include VerifyIt and validated database/ProxySQL,
backup and monitoring peers before final source allow-list hardening. Historical
integration records identify a secondary MySQL and ProxySQL nodes in this shared
cluster; do not assume that all current database clients are Operations.

[Evidence](../validation/evidence/production-firewall-verification-2026-11-28.json).
SR28-08 is **partially mitigated for the two tested source-to-primary paths**;
other database nodes/paths and complete least-privilege rules remain open.
PROD application rollout and split-node Alert Desk support remain pending.
