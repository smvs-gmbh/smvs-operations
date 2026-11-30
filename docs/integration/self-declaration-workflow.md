# Self-declaration workflow

## Annual cycle

The declaration is for the data year. The invoice is for the following year.
The original Airtable automation computes the declaration year as the current
year minus one. For the 2027 invoice, request 2026 sales and pack counts.

## Fee calculation

The annual fee preview sums the base fee, the quantity fee and the sales-group
fee before VAT. The published annual base fee is CHF 1,500 for every company.
The historical preview uses the imported base fee when available. Confirm
the policy for manual exceptions before using them in invoicing.

| RX quantity group | Pack count | Marginal quantity rate in CHF |
| --- | ---: | ---: |
| VG-001 | 0–50,000 | 0.009 |
| VG-002 | 50,001–1,000,000 | 0.007 |
| VG-003 | 1,000,001–2,000,000 | 0.005 |
| VG-004 | Over 2,000,000 | 0.003 |

Apply each rate to the packs within that band. Round the sum of the bands to
CHF cents using half-up rounding. The code in `app/domain/crm/declaration_fees.py`
contains the supplied eleven sales-group fees. The active Airtable mapping
uses JG-1 for CHF 100,001–3,000,000 and JG-300 for CHF 300,000,001 and above.
The old comment lists conflicting codes. The live Tally form currently starts
at CHF 100,001 and needs an explicit JG-0 option for turnover up to CHF 100,000.
Its visible inputs include packs sold, the turnover band and an optional
purchase order number. Separate name and email inputs were absent when checked.
Verify field and option identifiers against a sample webhook before enabling
intake.

The published page says “over” at both top thresholds while its preceding
bands end at CHF 300,000,000 and 2,000,000 packs. The implemented pack band starts
at 2,000,001, and the live form includes the CHF 300,000,001 sales boundary.

The legacy JavaScript reproduces all 542 available pack amounts for rows with
complete inputs. Decimal half-up differs from it by CHF 0.01 for 26 rows. In 36
rows the historical sales fee was zero despite a fee-bearing group. Preserve
the historical amounts and verify the reason for the zero fees before drawing
conclusions from the differences.

[Published SMVS fee model](https://www.smvs-gmbh.ch/gebuehrenmodell-und-vertraege/gebuehrenmodell) ·
[SMVS self-declaration form](https://forms.smvs-gmbh.ch/r/3xqQBG)

## Invitation and intake design

1. Create one declaration per internal MAH ID and data year. Resolve the MAH's
   SPOCs and review the recipient list. Preserve the addresses approved for the
   invitation.
2. Generate a cryptographically random Auth Code scoped to the declaration.
   Store a digest for lookup and pass the code as a Tally hidden field in the
   invitation URL. The account name and year in the form URL are display
   context. Resolve the declaration using the code.
3. Start by using Make for reviewed delivery. Record the delivery result in
   Operations. The planned SendGrid delivery uses one Mail Send API request per
   declaration, with one personalization per recipient and the same dynamic
   template and form link. This keeps recipient addresses out of each other's
   messages.
4. Verify the Tally webhook signature, identify the configured form and use the
   submission identifier to make retries idempotent. Validate the pack count
   and map the selected sales option to a JG code. Record the submission time,
   the reported count, the selected sales group and the derived quantity group.
5. Capture the provided name, PO number and email on the declaration. Review
   the submitted values before applying any of them to the MAH master record.
   In Airtable a non-empty PO number was copied directly to the MAH.
6. Review the fee and the invoice details before passing them to Bexio.

[Tally hidden fields](https://tally.so/help/hidden-fields) ·
[Tally webhooks and signatures](https://tally.so/help/webhooks)

[SendGrid personalizations](https://www.twilio.com/docs/sendgrid/for-developers/sending-email/personalizations)

## Confirmation after submission

Tally can redirect to a confirmation page after submission. Use a publicly
reachable Operations receipt endpoint once the signed webhook is implemented.
Pass the Tally submission identifier as a correlation value and use a separate
unguessable receipt credential for access to the stored result. The page may
briefly show that processing is pending because the redirect can arrive before
the webhook. After validation and calculation, show the annual fee excluding VAT.
Keep turnover bands, pack counts and amounts out of the redirect URL.

A Tally thank-you page with calculated fields can show an immediate estimate,
but would duplicate the tariff logic and could differ from the centrally
reviewed fee. The Operations receipt is the proposed approach.

[Tally redirect on completion](https://tally.so/help/redirect-on-completion)

## Local test workspace

Start from the project directory:

```sh
.venv/bin/python -m app.portal.test_workspace
```

Open [the test workflow](http://localhost:8013/workflows/self-declarations).
It has synthetic MAHs for two SPOCs, a missing SPOC, indirect billing and a
terminated agreement. Restart the test process to restore the starting dataset.
The test form link stays on the local instance. Create drafts, open the
two-SPOC draft and approve it. Open **Open test form link**, enter 1,000,000
packs and JG-70, then submit. The receipt should show CHF 38,600 excluding VAT.
Repeating the submission for the same invitation returns the original receipt.

Use this local simulation for workflow acceptance. For the live smoke test,
use a controlled test invitation to verify the real Tally submission, signed
webhook and receipt redirect once those endpoints are available.

## Manual declarations and explicit calculation

Operations → CRM → Self-declarations → **New self-declaration** records an MAH,
data year, RX packs and sales group. Received date, PO number and source reference
are optional. Manual entries retain the recording operator/time separately from
historical CSV source rows. The standard base fee is CHF 1,500; this form does not
introduce a manual fee exception policy. Duplicate MAH/data-year records are refused.

Open **Actions → Calculate annual fee** on the detail page to store the configured
fee calculation, its inputs, tariff version, operator and UTC timestamp. This is a
net annual-fee snapshot, not an issued invoice. The data year determines the invoice
year (N + 1). An unchanged calculation is idempotent. **Actions → Edit declaration**
changes manual entries only, retains history and clears the current calculation
so the operator must explicitly recalculate. Historical imported source rows and
invoice numbers/amounts are preserved; their available inputs can also be calculated
through the same action. This replaces the automatic detail-page fee preview.

Schema 0061 adds nullable local provenance/calculation history and a version counter
to existing declarations. No Tally intake, invitation dispatch, VAT calculation,
discount policy or Bexio invoice creation is added by this package.


## Target scope confirmed by owner — 2026-11-30

This decision supersedes the earlier proposed Bexio invoice-correction workflow.
Operations collects and manages self-declarations. It prepares a CSV for handover
to accounting. Accounting imports that CSV into Bexio as orders and creates
invoices there. Operations does not need to track whether an invoice was issued,
its invoice number or invoice status, nor perform Bexio invoice corrections.

- Permit corrections to every self-declaration, including historical imported
  declarations carrying legacy invoice references. A legacy billing reference
  must not block correction. Preserve the original source and attributable
  before/after history; an edit must invalidate the current fee calculation.
- Remove invoice-number and invoice-status fields from the active declaration
  workflow without destroying retained historical source evidence.
- Make the correct internal MAH association, MAH name and GLN explicit and
  verifiable before CSV handover. Define the CSV contract with accounting;
  unresolved identity must not silently produce an incorrectly assigned order.
- Record which declaration/calculation version was exported so a later correction
  and any subsequent handover remain explainable. Detailed CSV/re-export
  acceptance is still to be specified; no automatic Bexio action is authorised.
- The ad hoc Sintetica question about discount, VAT and invoice rounding is not
  a requirement to add those functions to Operations.

These are target requirements, not deployed behaviour. Current billed-record
edit guards and retained billing display remain until the corresponding change
is implemented and verified. VerifyIt app work is deferred by the owner.

Audit manipulation-resistance and a minimum five-year retention period are
high-priority validation requirements, including correction/export history,
protected evidence and demonstrated isolated restoration (CHG-003).
