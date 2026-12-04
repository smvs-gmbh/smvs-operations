# SMVS Operations User Guide

Open this guide using **?** in the portal header. This guide describes the current
CRM review tools and self-declaration preparation workflow. Application controls
are in English; imported names, messages and evidence retain their source language.

## Portal layout and text size

Module tabs appear above the page title. Catalogue tabs switch between **Overview**,
**Products** and **Batches**. Participant tabs switch between **Organisations**, **Locations**
and **Activity**. Detail-view tabs, such as **Root cause analysis** or **Original
data & evidence**, also appear above the title. Filters and data remain below it.

Lists and detail cards use the same text hierarchy across the portal: data values
are more prominent than button labels, while section headings stay compact.
Dashboard figures retain their larger size. Use **A−** and **A+** in the header
to scale the interface, including data and controls, together.

## Catalogue Overview

Open **Catalogue → Overview** for counts from the published Daily Snapshot.
Products with reported packs have a reported pack count above zero. Reported
packs are summed from the Products dataset. The batch count includes all
reported states, including expired batches.

**Serialisation by Swiss MAH** groups SAI-matched products by the SAI holder.
Agreement status comes from the linked CRM agreements and requires exactly one
non-archived CRM match by GLN. **Unassigned** indicates that the link could not
be established. **No signed agreement** indicates that the linked record has
no agreement marked Signed.

## Activity reporting periods

Open **User → Activity** and choose **Reporting period**: Month, Quarter,
Half-year, Year, Rolling days or Custom dates. Calendar periods use UTC boundaries.
The default is the last 30 complete UTC days, ending yesterday; on 2026-12-01 this
is 2026-11-01–2026-11-30. The exact dates are displayed beside the period name and
in Data coverage. This applies to Verification, IMT Fulfilment and organisation
activity history. Filters and section links preserve the reporting period.

Completed calendar periods compare with the preceding complete calendar period,
including its actual day count (September compares with all 31 days of August).
Rolling/custom ranges compare with an immediately preceding equal-length range.
An ongoing calendar period ends yesterday and is labelled In progress; comparison
with the full preceding period is withheld. Missing imports are gaps, not zero
activity. Compare figures only when Data coverage includes every selected date.
Exceptions here are reported exceptions, not alert cases.

Catalogue Products/Batches and participant Organisation counts describe the
published snapshot. They are stock figures, not transaction totals to add across
months; Activity period selection does not change those snapshot views.

## Alert Trends

Open **Exceptions → Alert Trends** for monthly alert counts, grouped by alert
type, and the top five organisations and products in the selected period.
Use **Show A2 and A3** to focus the chart. Open a month or ranking row to see
its alerts in Exceptions, including resolved alerts.

The report counts retained alerts using the source alert date in UTC. A month
marked * contains days without full query coverage. The End User country
filter uses the linked CRM country, including its imported value where applicable.
The requesting market is a separate field. Product names come from SAI.

## Navigate and review CRM records

Open **CRM** and choose **MAHs**, **Agreements**, **Self-declarations**, **Contacts**,
**End Users**, **IT Suppliers** or **Import review**. Open a record by clicking its
name or identifier. Related-record links end with **→**.

On a detail page, the navigation above the title provides **← List**,
**← Previous** and **Next →**. Previous/Next follows the originating list's view,
filters and order, including across pages. It stops at the first or last record.
Use the back link to return to that list.

Read a card without entering edit mode. Where available, choose **Edit** on a
section, then **Save changes** or **Cancel** for that section. Previous/Next
remains visible but disabled while editing or saving, and is enabled again
when all open section edits are saved or cancelled. Renaming a record can change
its position in the list.

### Keyboard shortcuts

Use these shortcuts without scrolling back to the record navigation. On Mac,
**Alt** means **Option (⌥)**. **Shortcuts** in the navigation opens a reference.

| Action | Shortcut |
| --- | --- |
| Next record | Alt + Shift + → |
| Previous record | Alt + Shift + ← |
| Next CRM tab | Alt + Shift + ↓ |
| Back to the originating list | Alt + Shift + ↑ |

Next CRM tab opens the next CRM directory and wraps after the last tab. It does
not move to another record of the same type. On a list page, the record and back
shortcuts have no destination; the tab shortcut remains available.

Shortcuts are paused in input fields, during section editing or saving, with
unsaved record-form changes, and while a toolbox or dialog is open. Save or
cancel editing and close the toolbox first. At a list boundary, Next/Previous
does not wrap to the other end of the list.

## Configure personal CRM views

A view saves a working list for your account and CRM directory: filters,
conditions, columns, column order and sorting. Other users keep their own views.

1. Choose a saved view under **View**, or start with **All records**. MAHs also
   offer **No agreement**, **No signed agreement** and **Ready for self-declaration**
   templates. Templates can be saved as personal views.
2. Use the search field for a quick search. MAHs support **Name or GLN**. Open
   **Configure view** for additional criteria in the right-hand **View toolbox**.
3. In **Conditions**, choose the directory scope and relationship filters where
   offered. Use **Add condition** to select a field, operator and value. All
   conditions must match (AND). Empty/not-empty conditions do not need a value.
   Dates use UTC calendar dates. Choose a sort field and direction as needed.
4. In **Columns**, use **Find a column** to select fields and the **↑/↓** buttons
   to arrange them. The record-link column stays selected. Column changes preview
   immediately. Fields labelled **imported** contain retained Airtable values;
   other profile fields and agreement lookups use the current CRM values.
5. Choose **Apply** to preview the current configuration without overwriting
   the saved view. Counts, pagination and detail Previous/Next navigation follow
   the complete filtered list.
6. In **Save view**, enter a **View name** and choose **Save view**. Use **Save as
   new view** with another name to keep the existing view. Tick **Use as my default
   for this directory** before saving to open the view automatically from the menu.

**Unsaved changes** indicates pending view changes. Closing the toolbox keeps
changes on the current page; save the view to retain them for future visits.
The toolbox stays open on the selected tab after Apply or Save. On wide screens
it sits beside the table; on smaller screens it overlays the page. Use **Close**
or Escape to dismiss it.

**Reset columns** previews the compact standard selection and order. Save the
view to keep that layout. **Delete view** removes the selected personal view after
confirmation. An editor opened before the same view was changed elsewhere must
reload before saving. Specific links retain their requested view and filters.

Earlier personal filter and column preferences are carried into **My view** as
the initial default. The former **My filters** configuration is replaced by views.

## Create a contact

Open **CRM → Contacts** and choose **New contact** beside the title. Enter the
name, function and communication details, then select **Create contact**. At least
a name or email address is required; a shared mailbox can use its email address
without a personal name. Select **Cancel** to return without creating a record.

The new contact can be edited or archived like an imported contact. Assign it
from a MAH or End User's Contacts section using the contact chooser.

## Use record actions

On MAH, Contact and End User detail pages, choose **Actions** beside Previous/Next
to open the right-hand toolbox. It contains archive/restore actions and, for
eligible MAHs, the transfer form. It starts closed. Use **Close** or Escape to
return to the record. On wide screens it sits beside the details; on smaller
screens it overlays them. Finish section editing before using record actions.

### Archive or restore a contact

Open **CRM → Contacts**, open the contact, then choose **Actions → Archive contact**.
In the list, use **Configure view → Conditions → Directory** to find **Archived
contacts**. Open an archived record and choose **Actions → Restore contact** to
return it to the current directory.

Existing assignments remain visible with an archived label. Select an active
contact for new assignments. Archiving is reversible and retains personal data;
it does not permanently delete a contact.

### Transfer a marketing authorisation holder

Use this workflow to record a transfer between two existing MAH records.

1. Open the source MAH under **CRM → MAHs**.
2. Choose **Actions** in the record navigation to open the toolbox.
3. Under **Transfer to**, select the receiving MAH.
4. Review **Agreements to mark as Transferred**. Signed agreements linked only to
   the source MAH are selected by default. Shared agreements start unchecked.
   Selecting a shared agreement changes its status for every linked MAH. Leave it
   unchecked if it should continue as signed.
5. Add a **Transfer note** with the reason or a reference if needed, then choose
   **Transfer**.
6. The source MAH and selected agreements are marked **Transferred**. The portal
   opens the receiving MAH and records the source, date and note under **Transfers**.
7. To display a historical agreement on the receiving MAH, open **Contract → Manage
   agreements** and link it. Use **Actions → Archive MAH** on the source when ready;
   its transfer history remains available.

For example, select **Celgene GmbH** as the source and **Bristol-Myers Squibb SA**
as the recipient. Select the signed Celgene agreement if it is part of the transfer;
keep the receiving MAH's continuing agreements signed.

## Review MAH invoicing and contracts

**Eligible for invoice** is in the MAH's **Invoice information** card. It means
invoices are addressed directly to this MAH. Otherwise, record the parent company
that receives invoices on its behalf. This field is also available as a view
condition and list column.

The **Contract** card displays current statuses and signing dates from linked
agreements. Changes to an agreement are reflected on its linked MAHs. Use
**Manage agreements** to correct assignments or **New agreement →** to create one.

## Review historical self-declarations

Open **CRM → Self-declarations** to search by declaration or MAH. In **Configure
view → Conditions**, filter by declaration year, unassigned records or repeated
source labels. A MAH's **Related records → Self-declarations** link opens its history.

**Data year** is the year of the sales and pack counts. **Invoice year (derived)**
is the following year: the 2027 invoice uses 2026 data. A declaration shows reported
RX packs sold, sales and quantity groups, and imported billing amounts. Repeated
labels may refer to differing source rows; review the rows individually.

**Imported status** is the last retained Airtable stage. It does not confirm a new
send from Operations. Views for live outstanding responses will follow the
invitation/send/receipt workflow once that lifecycle is connected.

### Preview the annual fee

In a declaration, **Fee calculation preview** shows the base fee, quantity-related
amount, sales-related amount and total in CHF. It uses the imported base fee when
present and labels the CHF 1,500 default when blank. Historical billing preserves
the original Airtable amounts.

## Prepare self-declaration invitations

1. Open **Workflows** and choose the data year. The invoice year is the following year.
2. Use **Preview candidates** to review current MAHs with a signed agreement and
   **Eligible for invoice** enabled. Existing declarations and drafts appear as
   already present.
3. Choose **Create drafts**. Each new draft has a unique form link.
4. Under **Review drafts**, open each draft and verify all recipients, including
   any Airtable SPOC suggestion. Multiple recipients are supported: enter one
   address per line or separate addresses with commas. The draft contains its form link.
5. Choose **Approve for sending** once the details are ready. Reopen an approved
   draft if corrections are required. Approval records the review; delivery is a
   separate step.

The workflow dashboard compares the selected cycle with the preceding data year.
Open **Previous cycle comparison** for imported statuses and MAHs that entered or
left the eligible list. An Airtable status shows the last recorded declaration
stage; use delivery records to verify actual sends.


## Personal views in record and report tables

Use **View** to choose a saved personal view or **All records**. Direct search
stays above the table. **Configure view** opens the right-hand toolbox:

- **Conditions**: choose the report scope, add conditions and set the sorting.
- **Columns**: show/hide columns and change their order with the arrow buttons.
- **Save view**: give the configuration a name and optionally make it your default.

**Apply** previews changes; **Save view** keeps them for your account. Products,
Batches, Organisations, Locations and Exceptions apply conditions across all
matching records before pagination. Related batch/location tables work the same
way. Other report tables filter the retrieved report scope, as indicated by their
row counter; change the report period/scope to retrieve different data.

**Actions → Download CSV** downloads the table's current view: displayed data
columns in their current order, matching rows and the applied sorting. A saved
view is not required. Column changes take effect immediately; apply pending
filter/search changes first if you want them to change the displayed results.
Paginated views export all matching pages. Report exports retain their current
report period/scope and do not request additional external reports. Selection
checkboxes and action links are excluded. The file contains UTF-8 text with
quoted comma-separated fields; source identifiers retain their leading zeros
in the file. Spreadsheet applications may still apply their own import formats.

Choose **Actions → Download Excel** when opening a view in Excel. The `.xlsx`
file stores GTINs, GLNs, serial numbers, batch identifiers and other text fields
as literal text, preserving leading zeros and long identifiers. Reported numeric
columns such as Packs remain numeric where Excel can represent them faithfully.
Values beyond Excel's numeric precision remain text. The workbook retains the
same selected columns, row scope and order as the CSV, with a frozen header and
Excel filtering. Oversized cells are rejected rather than silently truncated.

CSV itself carries no column types. Quoted CSV values can still be converted by
Excel on opening. For external files, import through **Data → From Text/CSV** and
set identifier columns to **Text**, or disable the applicable automatic conversions
in supported Excel versions. Formatting an already rounded long number cannot
recover discarded digits; reimport the original source. See
[Microsoft: keeping leading zeros and large numbers](https://support.microsoft.com/en-us/excel/keeping-leading-zeros-and-large-numbers).

The download shows progress and **Cancel download**. An incomplete or failed
retrieval does not produce a partial CSV. If source/count changes are detected,
reload the view and retry. A generation receipt records staff identity, UTC time,
source table, selected columns, view hash, row count and file checksum; it does
not claim that your browser saved the file. Formula-like text receives a leading
apostrophe so spreadsheet applications treat it as text.

**Actions** also opens existing table actions, initially closed.
Select records in the table, then choose an existing action. Selection applies
to the displayed page. Existing confirmation and audit requirements still apply.
Close either toolbox with **Close**, Escape or the backdrop on smaller screens.

## Review End-user registrations

Open **Workflows → End-user registrations**. The dashboard separates:

- **Awaiting email confirmation**: the submitted mailbox has not been confirmed.
- **Needs review**: confirmation was received; your review is required.
- **Ready for NMVS**: you approved the review; create the organisation manually.
- **NMVS created**: the manual creation and organisation ID have been recorded.

Open a registration to review the organisation, address, software and contact.
The provisional CRM End User and contact already exist; follow their links to
correct details. Possible duplicate names/GLNs require explicit checking. An email
confirmation does not verify an organisation's licence or authorisation.

Open the **Actions** toolbox and choose **Approve review · ready for NMVS**. You
can then use **View temporary security data** to obtain the exact security question
and answer for manual NMVS entry. Access is logged. After completing the work in
the NMVS, enter its organisation ID and choose **Record manual NMVS creation**.
This does not make an API request to the NMVS. The temporary question/answer is
erased at that point, on rejection, or through expiry cleanup; do not copy it into
review notes. Link the CRM End User to its NMVS organisation once a Snapshot
contains that organisation.

**Reject registration** and **Reopen review** require a reason. Reopening never
undoes a real NMVS organisation or restores erased security data. CRM changes after
approval require another review. If a contact email was changed, the old mailbox
confirmation does not verify the new address.

For pending confirmations, **Resend confirmation email** replaces the old link.
With direct Connect delivery, the status is updated immediately and no manual
synchronisation is required. A link expires after 24 hours; temporary registration security
data is retained for at most seven days internally. If it has expired, request a
new registration/secure collection as appropriate. `Accepted by SendGrid` is not
proof of delivery. An uncertain mail outcome is not automatically retried.

SMVS Connect forwards registrations to a limited private API; storage and mail
delivery run inside Operations. Connect has no access to the CRM interface or
the Operations database.

Since 2026-11-10 new registrations use the signed Tally webhook to SMVS Connect.
The user disabled the former direct Tally-to-Airtable integration and Operations
now runs the automatic confirmation-mail worker. It normally checks the queue
every 30 seconds. The full real-form smoke test passed, including automatic email delivery,
explicit confirmation and the transition to Needs review.

One synthetic registration named **SMVS Connect Acceptance Test 2026-11-10** is
retained for cloud acceptance. Do not approve it as a real organisation or create
it in NMVS. Previously sent legacy links still depend on the old PHP confirmation
endpoint and Airtable token store, which must remain available until those links
have expired or been reconciled. Make involvement in the former mail flow was
not confirmed; Tally's direct Airtable integration was the disabled producer.

### Permanently delete registration test data (administrators)

Open **Workflows → End-user registrations**, select the test registration and open
**Actions → Permanently delete**. Select **Also delete the linked CRM End User and
contact** to remove the complete test registration. Tick the explicit confirmation
and choose **Permanently delete registration**. This cannot be undone.

Without the CRM option, only the registration workflow is erased; the CRM records
remain and their registration link is removed. In CRM, administrators can also use
**Actions → Permanently delete** on End Users, contacts and MAHs. Linked registrations and contracts still require explicit review. With migration
0043, deleting a contact removes its contact assignments while retaining MAHs
and End Users; a source fingerprint prevents recreation by a repeated import.
This contact correction is local-only at the 2026-11-10 checkpoint.
Archive remains the reversible alternative.

Erasure removes form data, temporary security answers, confirmation tokens and
workflow notes. Old confirmation links stop working. Operations retains a minimal
deletion audit (operator ID, time, record type/ID) and a technical receipt marker
so Tally retries cannot recreate the erased registration or send another email.
An email already being sent must finish before deletion. NMVS organisations are
not deleted. Existing source imports and backups follow their own retention policy;
this action does not remove external Tally submissions or previously sent email.

To start directly from a CRM End User or contact, choose **Actions → Review
permanent deletion**. If a registration is linked, the review lists its End User
and contact and offers **Delete registration and linked CRM data**. Confirm the
complete scope explicitly. No separate removal of the relationship is necessary.
Use **Review registration or delete the workflow only →** if you want to keep the
CRM records. If deletion is blocked, the portal shows a readable explanation and
keeps all records intact.

### Imported MAH contact assignments

MAH **Contacts** uses persisted CRM contact IDs for SPOCs and Alert contacts.
When MAHs or Contacts are imported, missing role assignments are populated from
unique Airtable record-ID or exact imported-label matches. Several contacts may
share a mailbox and remain separate contacts. Existing manual choices, including
an explicitly empty selection, are retained. Archived MAHs/contacts and unreviewed
registration contacts are not automatically assigned. Ambiguous or missing
references are shown in the Contacts card for manual review; no partial list is
silently accepted for an unresolved role. **Imported contact references** retains
the original source wording for comparison.

### Review the proposed End-user investigation

In **Exceptions → Root cause analysis**, open **Shared investigation → Preview
End-user investigation**. This NMVO/Administrator-only page previews a limited
participant projection and versioned EMVO-guided checks. Choose **Pharmacy** or
**Wholesaler** and select **Update preview** to review the relevant workflow.

The view includes SAI product context, provided/stored batch, the full transmitted serial
number, its character count and the source observation. Where a retained exact same-location A7
Export/Destroy sequence is established by the existing evaluator, it can show the
successful operation and rejected repeat without exposing raw report rows or
other locations. Questions reference the supplied EMVO steps. Internal RCA notes
and raw error messages are excluded from the participant content. Matching Snapshot
batch constraints are shown separately for the provided and stored batch, with raw
format codes. They are reference observations, not proof of authenticity. A7 also
previews participant assessment choices and a separate known-issue flag; response
entry is not yet implemented.

This is a local, read-only design increment: organisation/location/recipient scope
still needs staff review. Intermarket responsibility and changed local assessment
basis are flagged internally. The workflow selector is a guidance choice, not an
identity or permission assignment. No invitation, case publication, contribution,
closure or deadline calculation is performed by this page. Opening the preview
does not retrieve reports; the explicit evidence-preparation action is described below.
Case persistence, the working-day calendar and scoped external access follow after
review of this projection.

### Automatic investigation pre-checks

Open **Exceptions → Root cause analysis**. **Intelligence · Automatic pre-checks**
shows the next evidence step, with expandable results for batch comparison,
Snapshot availability and serial length. A discrepancy is a lead to investigate;
a matching value does not establish authenticity. The reference Snapshot date may
differ from alert time. No value is repaired or confirmed automatically.

Where useful, **Prepare pack evidence** queues one exact-pack report in the
background. Existing reports or pending requests are reused across related
exceptions. Follow **View report processing →** to inspect progress; the report
worker must be running. A2 instead links to **Review upload history →**; a serial
length discrepancy calls for comparison with the pack first. IMT cases are not
automatically fetched by this action. An explicit refresh remains available in
**Pack audit trail** after reviewing an existing report's coverage.

Opening RCA or the staff-only participant preview does not request a report,
save a review or change work status. The participant preview is still not a public
case or an editable participant response form.

### Running imports in the local test system

**Run now** creates a durable import request. It does not start a scheduler
process. An active import worker must take the request; the Imports page shows
whether it is connected. **Manual import worker connected** means manual requests
can run but automatic imports are not being started. Without a worker, the queued
request remains visible and can be cancelled.

A normal **Daily Snapshot → Run now** now includes publication of Products,
Batches, Organisations and Locations using the already selected SAI reference.
It does not silently select a different SAI import. Older inputs and implicit
same-day corrections remain blocked. A historical Snapshot backfill only retrieves
and stages its selected date; it does not roll the current catalogue backwards.
Acquisition success and publication success are distinct: a publication failure
is recorded against the import execution with its acquired source job retained.

In **Imports → Run history**, expand **Failure details** on a failed or interrupted
execution. It shows the execution ID, recorded error code, elapsed time (or time
until an interruption was detected), an explanation and suggested checks. Where
available, acquisition/processing records show the last recorded source status
and failure stage. An explicitly linked source job is distinguished from activity
found only in the same time window; ambiguous activity is not assigned. A hard
worker termination may leave no exact cause recorded. Source processing success
alone does not establish that publication completed. Expanding details is read-only.

For local review, start the portal and `.venv/bin/python -m app.integration.scheduler --serve-manual` as separate processes. This worker
processes explicit manual import and evidence requests without triggering overdue
automatic imports. Normal scheduled operation still uses `--serve`.

### Search when linking an End User to an NMVS organisation

In **CRM → End Users → NMVS organisation → Link organisation / Edit link**, use
**Choose organisation** to open a searchable selection dialog. Search by name or
NMVS organisation ID; letter case and accents do not prevent a match. **Use
selection** updates the draft choice; **Save link** persists it. **Cancel** or
Escape closes the dialog without applying the draft. With JavaScript disabled,
the standard selection list remains available.

The displayed Snapshot date is the published participant reference. The Daily
Snapshot is generated once daily: retrieving it again does not include an
organisation created after that report was generated. A newer acquired/staged
report is also not the same as a newer published participant reference. Existing
one-to-one CRM links remain protected; an organisation assigned to another CRM
End User is unavailable for a second assignment.


### Local trial: MAH declaration lookups and Data integrity

In MAHs, open **Configure view → Lookups → Self-declarations**. Add up to eight
field/operator/value conditions and select **All conditions (AND)** or **Any condition
(OR)**. These conditions choose declarations within each MAH; the Conditions tab
filters MAH rows. Empty conditions include all related declarations.
Choose **Unique match** (exactly one candidate), **Minimum (Min)** or **Maximum (Max)**
on SD year or RX packs sold. For the latest declaration use **Maximum → SD year**;
for a fixed year add **SD year is 2025** and use **Unique match**. Numeric empty values
are excluded from Min/Max; reported zero remains zero. Ties and duplicate MAH/year
records never supply arbitrary values. A filter cannot hide the duplicate source
of a selected year. The separate Data integrity check still reports all duplicates.
Select **Columns to display** directly under **Lookups**. Each checked field
appears immediately as a lookup column; there is no second visibility choice.
**Columns** contains only fixed MAH fields and controls their visibility/order.
Lookup columns follow the fixed fields. Resetting fixed columns does not change
lookup choices. **SD year** and **Selection result** are optional and can be
unchecked. For example, choosing only RX packs sold adds only that lookup column.
Ambiguous selection and duplicate source errors are shown directly in affected
lookup cells, even when Selection result is hidden. Apply or save the view to
retain the complete selection for reload and exports.
If an output is used by MAH conditions or sorting, remove that dependency before
removing the output. All outputs refer to one declaration; Min/Max do not aggregate
individual columns. The highest year is not a receipt/approval status. Conditions,
sorting and CSV/Excel exports use the applied selection across all export pages.
Existing highest/fixed-year personal views remain readable and are converted when
saved through the new editor. The view supports one Self-declarations lookup and one Agreements lookup, configured
independently using the **Relation** selector. Multiple named definitions for the
same relation remain future work.

For **Agreements**, choose **Configure view → Lookups → Relation: Agreements**.
For the latest signed record add **Contract status is Signed**, select **Maximum
(Max) → Signing date**, and choose the desired columns. **Unique match** requires
exactly one matching linked agreement; several linked agreements are allowed.
Min/Max ignores missing signing dates, and equal dates remain ambiguous. Outputs
include Contract ID (opens the selected record), Contractor, Contract status,
Signing date, imported Start date/Termination date, and optional Selection result.
Signing date supports date comparisons using YYYY-MM-DD inputs. Imported start/
termination fields retain source text and support text comparisons; their format
is not guessed. A signing date or Signed status alone does not establish legal
validity at the current date. Changing the selected relation in the editor does
not discard the other relation's settings. Both selections survive apply, saving,
filtering/sorting, source-record return navigation and complete-view exports.

Opening a SPOC or Alert contact from a MAH or End User adds **← MAH: Name** or
**← End User: Name** beside **← Contacts**. The new link returns to that exact
parent's Contacts section and retains its original view context. It survives edit,
save and cancel, and opening the link in a separate tab. Previous/Next steps through
that parent's contacts. Direct entry from Contacts has no fabricated source link.
MAH links to individual agreements and selected self-declarations also carry a
source-record return link. Missing source records omit the contextual link.

Save this experiment as a separate personal view, for example **Lookup trial**,
so an existing working view need not change. The MAH detail shows the same lookup
scope with a source-record link where unique.

**CRM → Data integrity** reruns read-only checks. Choose the data year, check,
assessment or record type and use **Run checks**. Duplicate SDs are checked across
all years; missing SDs are review items in the current signed-agreement/invoice-
eligible population. No deadline or historical obligation is inferred. Contact
links retained only in the import need review; they are not silently treated as
confirmed assignments or automatically deleted. Open the linked records to review
findings. Rerun checks after an explicit correction.

The experiment applies no schema migration. Before reverting its Git branch,
remove separately saved trial views/defaults (or restore their private pre-trial
backup). A Git checkout does not restore database view configurations. New
assigned duplicate declarations are rejected by the import service; do not use
this trial to silently merge the existing conflicting historical records.


### CRM cutover: affiliations and retired fields

Contacts now has **Assigned organisations**, combining general MAH, End User and
IT Supplier affiliations with explicit organisational roles. In a Contact detail,
**Organisations → Edit** maintains general membership. A role-linked organisation
stays assigned while the organisation lists this person as SPOC or Alert contact;
change that role at the organisation. A person's general Function label does not
grant a role for every organisation. Manual membership removal survives reimport.
Missing/ambiguous source references are review findings under **Data integrity →
Unresolved organisation affiliation**; no guessed links are made.

Normal labels omit import suffixes. Retired Agreement fields, obsolete MAH source
fields/timestamps and the three raw Contact assignment columns are not offered as
normal columns. Original import evidence remains available. Logos are displayed
at the organisation name using the shared domain/source policy; raw Logo/Logo URL
columns are retired for MAHs, End Users and IT Suppliers. This displays existing
logo sources and does not create a new image archive.

If a saved view used a removed filter/sort field, the page shows a warning and no
records. Open **Configure view → Conditions**, replace/remove the **Removed field**
condition or choose a supported sort, and explicitly Apply/save. Display-only
settings are cleaned automatically; old Contact assignment display fields map to
the unified column. No original record is deleted by this cleanup.

Once CRM work is maintained in Operations, Airtable is a historical import source.
Reimport adds eligible new data without overwriting maintained CRM values. End User
reimports use exact source identities; missing/changed/ambiguous identities stop
for review. Operations backups, including new contracts and PDFs, are required
for recovery of post-Airtable work.


## API Access

Open **User → API Access** to investigate client integrations from retained NMVS
Daily Snapshot sections. Opening the page selects the latest successfully staged
delivery and fixes its import ID in the URL. This is an imported snapshot, not
a live access log or a claim that the product catalogue was published from it.
The delivery selector can inspect older retained snapshots without publishing or
combining them. Failed imports and result-reuse attempts do not contribute rows.

For a Barracuda WAF observation, search the User-Agent (for example
`Apache-HttpClient/4.5.5 (Java/17.0.12)`). Under **Configure view → Conditions**,
combine **User-Agent contains** with **IP address contains**, the API service and
last-request source-date boundaries. General search covers organisation, location,
client, User-Agent, IP and supplied API context. Column conditions also support
exact IP/client comparisons. All conditions and sorting apply before pagination.
Optional columns include API/requested versions and the last-request source date.
Save a private view to repeat the investigation. **Actions → Download CSV** or
**Download Excel** exports the displayed columns and matching rows across pages.
Client and other identifiers retain their source text; Excel provides typed text
cells for identifiers.

The three metrics count matching source observations and distinct supplied
organisation/client IDs. They do **not** count requests, timeouts or traffic
volume. The same integration can appear in several API sections. A User-Agent
can identify a shared library used by different integrations; combine it with IP,
client, organisation and date. No automatic known-client classification is made.

**NMVS original →** shows the exact row, section, import and snapshot provenance,
with a return to the filtered view. Organisation/Location links appear only when
the participant directory was published from that exact delivery. Original IDs
and organisation names remain visible for historical/unmatched observations.
Missing sections are shown separately from supplied sections containing no rows.

A supplied last-request timestamp is source evidence, not a complete request
history. Date scope uses its supplied ISO date; timestamps remain unchanged.
These sections do not supply WAF timeout events, traffic volumes, URL paths,
business operations, destination market or IP geolocation. A Verification API
observation alone cannot confirm an intermarket request to Sweden. Correlate the
matching identities with the WAF report and the relevant service/transaction logs.


## Multiple requesting markets in Exceptions

Open **Configure view → Conditions → Requesting markets**. Open the market
selector and tick each required market; for example DE and NL. The market
selection uses OR: an Alert from either market qualifies. Other active filters
still apply. **Apply** previews all matching rows before pagination; **Save view**
preserves the selection. Use **Select all** to begin with every listed market,
then untick codes to refine the selection. **Clear selection** returns to All
markets, as shown by the selector summary. Escape closes an expanded market
selector before closing the surrounding View toolbox. The native multiple select
remains available if enhancement is unavailable.

Existing `market=DE` links still work. New links use one canonical value, such as
`market=DE,NL`; native repeated values are redirected into this form. Detail
Previous/Next and the return to Exceptions preserve the market scope. CSV/Excel
exports preserve the same selection across pages. Unknown saved/query codes remain
visible with zero matching source rows instead of being silently cleared.

**EU · Hub/OBP** identifies OBP-origin Hub transactions in the requesting-market
context. It does not denote unspecified target countries or distribution to every
NMVS. Product destination markets are defined separately in the product master
data; the corresponding batch/version context must be used when investigating
where pack data was distributed. Incoming IMT Alerts may have an unset Intermarket
flag. Requesting market, destination-market configuration and last pack update
market are separate source assertions.


## Imported date ranges in Exceptions and Alert Trends

In Exceptions, open **Configure view → Conditions**. **From/To (UTC)** are bounded
by successful imports in the current source connection, capped at UTC today.
Days with no Alerts remain selectable. With no imported periods the fields are
unavailable. The displayed outer range does not establish complete coverage;
Alert Trends continues to show coverage gaps.

Use **Last month**, **Last 3 months**, **Last year** or **All**, then **Apply**.
Shortcuts end at the latest imported day, using rolling calendar months/years
and inclusive dates, clipped to the first imported day. For example, with data
through 2026-11-26, Last month selects 2026-10-27–2026-11-26. **All** selects the
entire imported period, including more than a year, while retaining markets,
case status and other filters. Choose All case statuses separately for totals.

Save view stores the resulting explicit dates; it does not create a rolling
subscription. Paging, Alert Previous/Next/return and downloads retain these dates.
Use a shortcut again to include newly imported dates. Old saved/link dates outside
the imported range are constrained to that range. No fresh NMVS request is made.
Alert Trends provides the same date editor and shortcuts with its own Apply button.


## Pack Audit worker status

The Pack Audit page shows **Development** or **Production**, worker liveness and
the last UTC heartbeat before you request a report. With no current worker,
**No recent background-worker heartbeat** explains that new requests can be saved
but must wait for a worker. Your request is retained; submitting it again does
not add a duplicate. Use **View background-worker status →** to inspect Imports.

Pending requests distinguish waiting for a worker, a normal queue, recorded
competing import/report work, scheduled retry and retrieving the report. A fresh
heartbeat with no pickup after two minutes (excluding restart/retry grace and
recorded competing work) shows **Queue pickup delayed**. A running request with
stale heartbeats shows **Processing status not confirmed**; this does not prove
that the NMVS report failed. Request time and attempts are shown alongside status.

The worker sends a heartbeat every 15 seconds; a heartbeat older than 60 seconds
is stale. Pending Pack Audit pages refresh local status every five seconds, so
recovery becomes visible without another report submission. These checks do not
start a worker. Local review needs the separate `--serve-manual` process described
above; production uses its supervised scheduler. Liveness is evidence of a recent
worker, not a guarantee that an external report is ready.


## Optional Alert Desk comments (local pilot)

Every supported participant finding has a **Comment (optional)** field, including
**Still investigating** and **Root cause not on my side**. Add up to 1,000 characters
of details or a progress update. The comment is separate from the selected finding
and CAPA; switching the finding keeps the draft. **Update findings** submits both.
Your comment appears in the confirmation and is restored when reopening findings
to amend them. SMVS sees it with your submitted finding. Empty comments are allowed;
this is not a separate comment-only messaging function. Personal saved templates
are planned under CHG-020 and are not part of this first increment.


## My comment templates (local Alert Desk)

For verified End-user/MAH access, the Comment area now includes **My templates**.
Write a comment and choose **Save as template**, enter a name and select **Save new
template**. Saving does not change or send your comment. Select a saved template
and choose **Insert** to copy its text to the cursor position in the comment. The
result remains editable; existing selected text is preserved. Insertion is rejected
if the resulting draft exceeds 1,000 characters; nothing is silently truncated.

Select a template and choose **Manage templates** to change its name/text, then
**Save template changes**, or **Delete template** to remove it from your library.
**Cancel** closes the editor. Rename/delete do not change earlier submitted comments
or the current comment draft. **Reload list** refreshes saved names/versions after
changes elsewhere. Stale edits are rejected; keep/copy your draft before reloading
an edited template. Previously submitted finding text stays in its own history.

Templates are stored on the server for your verified CRM contact, role and
organisation context. They work across your authorised cases and renewed sessions;
other contacts do not see them even within the same organisation. Invitations/session
links are not the owner. A shared verified contact/mailbox is a shared identity, not
an independently identified person. Maximum 50 active templates, 80-character names,
1,000-character plain text. Identical normalised names within your library are
rejected. No placeholders or automatic finding/CAPA selection, sending or closure.

Each create/edit/delete or draft insertion is recorded with its case/access and
text version. Removed library entries are retained in audit history; this is not a
personal-data erasure action. These controls do not appear in a case-token-only
legacy view or the internal NMVO closing-note editor. Template failures do not
prevent typing and submitting a normal comment. The [local synthetic workspace](http://localhost:8021/) provides separate End-user and MAH libraries for testing.


## Compact Templates menu and separate management (local)

In an Alert investigation, use **Templates ▾** beside Comment, then select a named
item to insert it into the editable draft. The editor and configuration buttons
now live on **My templates**, available from the participant navigation. Select an
item there to rename/edit, use **New template**, or delete it. **Save current comment
as template…** in the compact picker opens that separate page with the comment
prefilled. Supply a name and save; no finding is sent by template management.

Use **← Back to [Alert ID]** to return. Unsubmitted comment, finding and applicable
checks/CAPA are preserved for this explicit transition in the same tab, for up to
30 minutes. If the Alert or its latest finding/progress changed while away, only
the comment is restored and a message asks you to review current answers. Published
source identifiers are always current; the old draft cannot restore stale source
IDs or a submission key. Different verified sessions/contact/role contexts do not
inherit the snapshot. If this browser blocks session storage, navigation warns
before leaving an editing draft. Draft text is not put into links.

This temporary browser draft differs from your durable personal template library:
templates remain on the server across cases and renewed access, while unsent draft
restoration is limited to the same tab/session. Library access still requires an
authorised Alert context; with no accessible Alerts the entry explains that limit.
The existing API, ownership, version checks, limits and audit receipts are unchanged.

### Record a self-declaration received outside Tally

1. Open **CRM → Self-declarations → New self-declaration**.
2. Select the MAH and data year, then enter RX packs sold and the declared RX sales
   group. Optionally record the received date, purchase order and source reference.
   The invoice year is the data year plus one. Create the record.
3. Open **Actions → Calculate annual fee**. The detail page retains the base,
   quantity and sales components and the total in CHF excluding VAT, with the
   calculation time and operator. This action does not create or send an invoice.
4. Use **Actions → Edit declaration** to correct manual inputs. Saving changed
   inputs requires a new explicit calculation; earlier calculation history remains.

There can be only one assigned declaration per MAH/data year through manual entry.
If a record already exists, open it rather than creating a second declaration.
Imported source rows remain read-only; their original billing values are preserved.

If an invitation already exists for the selected MAH/data year, **Record manual
response** on its Actions menu records the received values on that existing
record. A duplicate creation attempt opens a review form with the entered values
preserved; **Save response** explicitly confirms the update. Original Airtable
source rows remain unchanged. The MAH/year are fixed, and records with billing
references or completed declarations are protected. After saving, use **Calculate
annual fee**. **Edit manual response** permits corrections before billing and
invalidates the current calculation while retaining its history.


## Automatic A7 local completion

Open **Settings → Intelligence → Rules** and use **Automatic local completion ·
A7 Export / Destroy**. Choose Export, Destroy or both; optionally restrict source
markets, eight-digit operation codes and elapsed PLU-to-alert minutes, or require
an additional retained Pack Audit Trail. A code filter excludes missing codes.
The fixed core requires complete, consistent pack identifiers, the same Location
and market, matching reported/requested state and a PLU earlier than the alert.

Save a configuration reason. To activate, select **Enable automatic local
completion** and acknowledge retained/future scope before **Save automatic rule**.
To pause, clear Enable and save a reason. Configuration history retains actor,
version and reason. The worker reports its last pass, evaluations and completions.
Its 100-candidate batches run without contacting NMVS or AMS. GET preview never
changes a case; choose **Automatic local completion rule** in the preview selector.

Individual investigations, prior decisions, participant findings and shared files
remain for manual review. Foreign-market matches complete SMVS support only.
The case audit retains the evidence and exact rule configuration. The separate
manual Pack Audit Trail rule remains available. A2/A3 are not processed here;
local completion does not alter Hub status, release or change the pack.


## Exception rule configurator

Open **Intelligence → Manage exception rules → New exception rule**. The initial
conditions are an editable A7 Export/Destroy template; a new rule is paused.
Name the rule, combine **All conditions (AND)** or **Any condition (OR)** groups,
and choose fields/operators from the typed catalogue. Up to 30 conditions and
three nested groups are supported; a source namespace supports up to 25 rules.
Codes and pack identifiers remain text, including leading zeroes. Text and field
comparisons are case-sensitive. Missing/invalid values do not satisfy comparisons,
including comparisons of two missing fields. Use **is missing** explicitly if needed.

**PLU → alert interval (minutes)** is alertDateTime minus packLastUpdateTimestamp,
not the ingestion time. Both timestamps must be unambiguous. Expiry comparisons
accept an ISO date or YYMMDD in 2000–2099; invalid calendar values cannot match.
Source values remain unchanged. Preview explanations distinguish original values,
retained mappings and the derived interval.

Choose **Mark for manual review** to set eligible cases To do, retaining their
rule evidence in the local audit. This does not close a case. **Complete local A7
repeat** additionally enforces the reviewed A7 Export/Destroy evidence profile:
complete identity, consistent original/retained facts, matching operation/state,
same Location/market, a prior PLU and confirmed responsibility. Its safeguards
cannot be removed by editing predicates. A2/A3 remain manually assessed. The
optional additional Pack Audit Trail requirement only applies to A7 completion.
Neither action changes AMS Hub status or pack state or sends email.

**Preview current conditions** scans retained exceptions in the current source
namespace without saving configuration or decisions. It shows total condition
matches, eligible actions after protection checks and the first 25 matching
examples with explanations. These are counts for the scan, not a reservation
against concurrent changes or other rules. Execution rechecks evidence and work
under lock. Existing decisions, manual work, participant findings, shared files,
SMVS requests and instructions are protected for both actions.

Provide a reason to **Save rule version**. Enabling requires acknowledgement of
retained and future scope. Workers run enabled rules in ID order per pass, in
bounded batches; a prior decision or review mark protects that case from later
rules. This is not a configurable priority or conflict-resolution system. Review
possible overlaps before enabling. Pausing requires a reason and stops future
batches, without undoing previous actions. Revisions remain available in history;
each action references its exact rule revision. Legacy A7 configuration transfers
its settings/activation once; original legacy revisions and audit remain available
under **Intelligence rules and legacy history**.

### Local closing note on exception rules

For **Complete local A7 repeat**, optionally enter a **Local closing note** (up to
1,000 characters). Preview shows the exact note that would be recorded. It is
separate from the configuration reason: the reason explains who approved the rule
change, while the closing note describes the resulting case completion. Each
completion saves the note with the exact rule revision. Operations displays it
in **Root cause analysis** and **Audit trail**, including line breaks. Later rule
edits cannot change earlier closing notes. Marking a case for review cannot create
a closing note. Notes remain local to Operations and are not sent to the AMS Hub.


### Local completion versus Hub closure

**Local case status** in Exceptions describes Operations work only. Completed
cases show **Hub closure: Not verified** unless matching Hub evidence is retained.
The case, RCA and Hub-history views show local completion separately from observed
Hub status. An explicit read-only Hub lookup shows its observation time; it never
sends a closure request. Historical/background evidence is labelled as such and
must be refreshed before a later Hub action. Missing/failed checks do not mean
that the Hub alert is open. A source revision or environment mismatch cannot
confirm a closure. Existing work-status filters continue to use local status.

A retained rule closing note is shown with the rule/version and an audit link.
**Hub reason mapping: Not reviewed — local note only** means that the original
local note still needs eligibility and reason-code review before any future IQE-
qualified Hub script. New rule decisions explicitly record a local target and
unreviewed Hub mapping. Earlier decisions are not rewritten; their existing note,
configuration and source hash remain the evidence. No Hub actions or API reason
mapping are enabled by this display.

## Compact reporting and location overview

**Activity → Reporting period** is closed initially. Its summary shows the selected
period and exact UTC dates; open it to change the range. Keyboard users can focus
the summary and press Space or Enter. The footer stays at the bottom of the window;
page content and final actions retain space above it.

**Locations** shows CH, LIE, Active and Suspended across the published snapshot,
independent of list filters. Countries come from linked CRM End Users because the
NMVS location report supplies no country field. Unknown countries are stated
separately. Suspended includes the NMVS Location Status values Suspended and
Organisation Suspended; it is not inferred from the organisation's current status.
Deleted locations remain in the directory. Country and status counts overlap.

**Exceptions → Pack & product** shows the original Product Code / Scheme. A
Normalised GTIN14 appears separately only if its value differs from the source
code. Original data and SAI matching keep their existing semantics.


## Monthly EMVO OBP reports

**User → OBPs** is a separate source reference directory. **CH uploaders** lists
OBPs appearing in the CH PMD report; **MAH → OBP** shows the reported EMVS MAH IDs
and their OBP relationships; **OBP Portal** includes Portal-only entries. Open
an OBP for the reported MAHs and SPOC/assistant contacts, labelled by source and
reporting month. These are not CRM Alert contacts and do not grant access.

An administrator opens **Imports → EMVO MAH reports**, selects the reporting
month and drags one or both monthly CSVs into the Drop-Zone (or uses **Choose
CSV files**). **Review import** validates the whole selection without replacing
current reports. Inspect the counts, warnings and original fields, tick the
confirmation and choose **Confirm import**. Cancelling leaves the
current reports unchanged. A preview expires after 30 minutes. If another import
was confirmed in the meantime, upload again to obtain a current preview.

Each included type replaces its previous current snapshot; an omitted type is
unchanged. Different source months are explicitly flagged. Current originals can
be downloaded from the import page. There is no monthly contact-history view.
CP numbers are not OBP organisation IDs. A missing Portal ID is never inferred
from a name; a missing report entry does not establish inactivity.

Product and CRM MAH pages offer related OBPs where explicit NMVS source IDs or
a unique GLN through SAI-matched products support the connection. The MAH page
link is a product-based reference view, not an automatic CRM relationship.


## OBP and SMVS agreement report

Open **Reports → OBP & SMVS agreements**. The report uses the current published
NMVS products and current SAI/CRM assignment, not a historical upload log.
Open **Configure view → Conditions**, set **SMVS agreement** to
**No signed agreement linked** and choose **Apply** to review assigned
CRM MAHs without an explicitly linked agreement with status Signed.
**Assignment to review** keeps missing OBP/EMVS IDs, SAI/GLN matches and
missing/ambiguous CRM identities separate. Archived CRM MAHs are excluded.
Parent-company agreements need an explicit MAH link to count as coverage.

Search by OBP, MAH, GLN, EMVS MAH ID or product code/name. Open **Products →**
for the group's current product records and agreement links; use **← Report**
to return with search and status retained. CH PMD listing means the exact
OBP/EMVS MAH pair appears in the latest imported monthly report. Absence does
not establish inactivity. A source EMVS MAH can differ from the Swiss SAI
holder. Confirm any missing agreement in the CRM before drawing conclusions.
The report does not change products, agreements, contacts, permissions or alerts.


## Alert workload overview

The Exceptions overview shows **Matching alerts**, **Locally open** and
**Locally completed** for the current complete filter selection, including
Configure view conditions and all matching pages. Applying filters or reloading
refreshes the figures. It is not a live background monitor. With Case status
Open, completed cases are excluded; choose All to see both groups. A stale
local decision requires review and counts as open.

**Retained total** below the tiles counts the complete retained source inventory
across imported periods, including locally completed cases. Local completion
does not remove source alerts. Unresolved source dates remain accessible via
the existing date-quality notice/filter. **Local processing completed** is the
shared completion label for domestic and foreign-support decisions. The stored
reason and source authority remain unchanged. Local completion is separate
from observed AMS Hub closure and does not send a Hub closure request.


## Exception-rule actions and priority

Choose conditions independently of **Complete locally** or **Mark for manual
review — keep case open**. Local completion requires a Closing Note; it is stored
with the winning rule version and case audit. **Close in AMS Hub** is unavailable
until IQE qualification. Local completion does not change Hub or pack state.

Rules execute by ascending rule ID, displayed as priority. The first matching,
executable rule wins regardless of scan position. If a review rule comes first,
later rules cannot complete that case. Existing decisions and investigations
are protected. Preview identifies earlier-rule precedence; it does not reserve
cases against subsequent data/configuration changes. Existing decisions are
not recalculated when the rules change. Pausing does not undo past decisions.

The existing A7 rule uses Complete locally and retains **Verified repeat-operation
evidence** as a condition, preserving its former evidence checks. New A54 or
other rules use their own conditions with the same general action. No additional
action implementation is needed for another error code.


## Rules workspace

Intelligence opens Rules. Edit a rule using Conditions, Action and Closing note,
then Save changes. A Change note is optional. Author/time/settings are retained
automatically in History; technical revision numbers are not part of normal editing.
Preview matches is read-only. Review activation / Apply changes explicitly confirms
the effect on retained and new matching exceptions. Pause rule retains the saved
settings and does not apply unsaved edits. Hub closure is unavailable.

Edit order moves rules up/down; Save order applies the complete sequence. The
first matching executable rule wins regardless of scan position. Existing decisions
and investigations are protected, including prior review marks. Reordering does not
recalculate previous decisions. Rule ID remains a stable identifier.

Each alert's Root cause analysis and Audit trail show Recorded rule decision,
including the criteria, observed/expected values and Closing Note applied at that
time. Later rule edits do not change the retained evidence. Historical records
without a recorded comparison value say so; current values are not substituted.
