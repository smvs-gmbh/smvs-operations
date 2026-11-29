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

## Executed checkpoint — 2026-11-29

Application commit `1a6d2cb17b13d2835e8e465867a65ebaf38169df` is installed
on DEV, TEST and PROD, schema 0058 unchanged. DEV loopback participant services,
existing disposable workspace and staff portal were restarted preserving private
configuration. Workspace role sessions renew by the existing fixture startup
behaviour; findings were not reset.

TEST: 715 candidate files verified, all four services run in the new release,
all 80 table fingerprints and runtime configuration unchanged. Thirty-five
isolated hosted authentication/attachment/hosted-mode tests pass. The expanded
suite initially required dummy DB settings absent from the earlier smaller
harness; adding dummy user/password with loopback port 9 fixed the harness,
without real credentials or application changes. Previous source 7256e053 is
retained; rollback metadata/configuration is under
`backups/dropzone-1a6d2cb17b13`.

PROD: 434 Operations and 32 gateway hashes verified on the same application
commit. All four Operations services and the gateway are running. Thirty-six
original CRM, participant and staff-auth table fingerprints match before/after
installation. Existing runtime configuration, SendGrid sender/key/template and
schema are unchanged. Protected source/configuration backup:
`backups/dropzone-1a6d2cb17b13-native/source-config-before.tar.gz`. Previous gateway
release 7256e053 and its runtime remain available. Reversal restores source and
gateway link only; never reset newly collected participant evidence.

646 local application tests and 35 targeted tests pass. Actual Chrome/local
fixture checks cover local thumbnails under the deployed CSP, multi-select/drop/
paste, removal, size/count limits, busy state, per-file progress and retry after
a deliberately lost acknowledgement following storage. Exactly three files
remain after retry. Mobile wraps without overflow and exposes the native camera
capture input; physical camera and clipboard permission prompts remain browser/
device-dependent. Quota UI testing confirms three intercepted messages followed
by a visible wait error, with no fourth message.

DEV/TEST/PROD public GET checks return 200, show Open Alert Desk, allow only the
necessary additional local blob image source and serve exact committed JS/CSS
bytes. No real email request or hosted participant session was created for
acceptance. Owner should reload the page before their normal sign-in/upload test.
This remains an executed pilot checkpoint, not formal QMS approval.

[Secret-free execution evidence](../validation/evidence/dropzone-and-mail-limit-2026-11-29.json).
