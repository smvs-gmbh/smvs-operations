# Dropzone and sign-in limit feedback — CHG-039

Owner-approved dropzone adds multi-file selection/drop/paste and optional mobile
camera input, local raster thumbnails, queue removal, progress and partial retry.
Uploads retain the existing per-file API and submission key until acknowledgement;
a lost response after storage must not duplicate evidence. Existing five-file,
5 MiB, signature/type, version, role and closed-case rules remain authoritative.
The client reserves capacity for existing files and the current queue. Failed
list refresh blocks further uploads pending reload. Local preview object URLs are
released when removed/confirmed. Only PNG/JPEG signatures are previewed; no remote
images are loaded. CSP permits blob: for images only. Camera/clipboard availability
depends on the device/browser; selection and keyboard paste remain available.

Read-only owner-email diagnostics found five address-budget requests with three
accepted mail submissions, explaining two suppressed requests. Exhaustion now
returns 429 with Retry-After and neutral wait text for both known and unknown
addresses. Counters commit before returning the error. The quota stays three per
15 minutes; no idle/absolute session, MFA, recovery or link-revocation policy is
changed. Open Alert Desk replaces the confirm heading/instruction. No SendGrid
key/template, schema, dependency or data migration change.

Local verification: 646 application tests, 35 targeted tests and real Chrome UI
checks with a disposable SQLite fixture and intercepted local mail. The browser
uses actual upload endpoints and local files, injects a lost response after commit
and verifies three retained files after retry. Also checks MIME/size/count UI,
clipboard/drop, duplicate select/submit, mobile wrapping and visible sign-in quota.
No real participant credentials, mail or hosted sessions used.

A broad initial pytest collection imported ignored local deployment helpers.
Their expected-release assertions rejected execution before installation; read-only
checks confirmed TEST/PROD stayed on 7256e053. Helpers were renamed and application
tests were rerun explicitly under tests/. This is not counted as a successful
check. All deployment must follow the committed source and normal preservation
checks, retaining configuration/manifests and the previous release for reversal.
