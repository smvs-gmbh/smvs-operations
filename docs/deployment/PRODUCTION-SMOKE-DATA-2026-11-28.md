# Owner-authorised synthetic production smoke data — CHG-036

The owner explicitly requested fictitious organisations, products and exceptions
for a bounded production smoke test on 2026-11-28. This authorises this additive
dataset only. Production authentication and environment gates remain enabled;
the generic TEST workspace seed/reset must never run against production.

The namespace is `smvs-production-smoke-20261128`. Effective Medicines Switzerland
[SMOKE] is the MAH; Swift Pharmacy [SMOKE] is the End User, with two requesting
Locations. A third, unrelated Location tests ownership exclusion. Three products
use internal `EMS-SMOKE-*` codes under scheme `SMOKE`, without GTINs. Product names
are explicitly labelled synthetic and are never represented as SAI data. No SAI
holder, preparation or package is created. Current product/batch and participant
publication pointers, normal exception lists and the normal catalogue stay intact.

Eight exceptions cover two A2, two A3 (one unrelated Location), A7, domestic A24,
foreign A24 and A52. The foreign A24 deliberately carries a Swift last-update
Location while its requesting Location is foreign; it must remain invisible to
Swift. MAH sees five routine cases initially; Swift sees six own-Location cases.
A7/A24 MAH visibility remains conditional on an explicit request/own-cause finding.

Two dedicated synthetic CRM contact records retain the approved email addresses:
Reinhold Sojer as MAH and Nicolas Florin as End User. Existing real contacts are
not reassigned. Seeding does not create access grants, invitations, participant
sessions, findings or deliveries. Existing invitation controls remain required.
The protected staff overview `/workflows/alert-desk/smoke` links to invitation
directories restricted to each synthetic organisation.

NMVS pack-report creation is rejected centrally for the reserved namespace,
including if a product scheme is subsequently changed. Hub lookup is skipped.
Public lists/cases and staff detail pages label the dataset as synthetic.

## Installation and verification

Commit tested development source before deploying. This is a source-only change
on schema 0058; no dependencies, schema, proxy, firewall or authentication changes.
Verify installed source manifests first and retain a protected source backup.
Deploy Operations and the minimal Connect gateway from the same source commit.
Retain existing runtimes and configuration. Verify health and service status.

Run `python -m scripts.seed_alert_desk_production_smoke --actor-id ID
--confirm-production-smoke` with the existing production process configuration.
The command checks the identified Operations database/primary and defaults to a
rolled-back preview. Review the three products/eight exceptions before adding
`--apply`. Actor ID must identify an existing active NMVO/admin. No secrets are
accepted on the command line. The two publication pointers are checked unchanged.
Verify native MySQL role/location queries, original CRM records, SAI counts,
normal exception totals and absence of grants/deliveries. A second run must leave
findings intact and return `created: false`. Retain secret-free execution evidence.

## Reversal and remaining acceptance

Restore the previous source and gateway symlink from the protected source backup
if activation fails. There is no DDL rollback. The seed transaction is atomic.
After data commit, do not reset or silently delete evidence: revoke synthetic
participant access and archive the two synthetic CRM organisations/contacts if
ending the exercise. Any later permanent cleanup must be separately reviewed
against the namespace and retained findings/evidence; never match by email alone.

Real invitation delivery, participant passkey/browser interaction and full findings
acceptance require the owner's normal invitation/login flow. This fixture does
not resolve or waive the open ProxySQL firewall finding in SAR-001.

## Executed checkpoint — 2026-11-28

Installed application commit `e5cc5887c85147a84e407a98ee9ea0adea6450ae`
on Operations and the standalone Connect gateway. Verified 434 Operations files
and 32 gateway files. Schema remains `0058_alert_desk_attachments`; configuration,
existing runtimes and public registration remain intact. All four Operations
services and the gateway are running. Backup: Operations
`backups/production-smoke-e5cc5887c851/source-config-before.tar.gz`; previous
gateway release `8951969bdcf576185a9950c899eafab886abcf18` is retained.

The native preview was rolled back before installation. The additive seed then
committed MAH 119, End User 63, three product-source records 34436–34438 and
eight exceptions 22247–22254. Original data checked across 44 tables; 38 original
row fingerprints preserved. SAI totals remain 1,364 holders, 26,043 preparations
and 63,237 packages. Current publication mapping 13 and participant mapping 5
remain unchanged. Idempotence passed inside the initial transaction and again
after commit. Native MySQL visibility is five MAH and six End User cases.

Development: 646 tests pass (one existing Starlette/httpx deprecation warning);
five new isolated hosted tests pass. Native read-only rendering covers the staff
overview, eight exception pages and two scoped invitation pages. All eight NMVS
report requests are rejected by the signature guard. An unauthenticated live
request to the staff overview returns 303. Public Alert Desk and account sign-in
pages and existing registration return 200 with CSP. Scoped participant banners
are exercised by regression tests; no live participant session was fabricated.

The synthetic CRM assignments resolve Reinhold to the MAH and Nicolas to the
End User. Both invitation rows are **Not invited**. Access/grant/event counts
remain zero: no invitation, session, finding or email was generated. This is an
executed pilot checkpoint, not formal QMS approval or completed user acceptance.
See [secret-free execution evidence](../validation/evidence/production-smoke-2026-11-28.json).

### Owner smoke-test sequence

1. Open the protected Operations overview `/workflows/alert-desk/smoke`.
2. Follow the MAH/Reinhold invitation link, select the single synthetic contact
   and send the invitation through the normal form. Repeat for End User/Nicolas
   only when ready. No actual business contacts need reassignment.
3. Sign in through the received invitation; subsequently test magic-link and
   passkey access. Use separate browser profiles for the two roles.
4. Confirm five initial MAH cases (A2/A3/A52) and six Swift own-Location cases.
   Foreign A24 and unrelated-Location A3 must be absent for Swift. A7/A24 must be
   absent for MAH unless explicitly requested. Every case/list must show SMOKE.
5. Enter a test finding on a SMOKE case, optionally add comment/attachment, then
   inspect its Operations audit trail. Preserve the evidence for review.
