# Email sign-in feedback — CHG-038

Frontend-only changes to login.html, login.js and case.css. The pending state
disables both sign-in actions and email editing until completion. Completion
restores controls, retains the address and focuses the Check your inbox notice
inside the active panel. The button then offers Request another link. Errors are
visible/retryable, including after an expired magic-link confirmation. Neutral
backend wording is retained; no claim that an address exists or mail was delivered.

19 participant-login tests pass. Chrome executes the actual JS against disposable
local delayed/error responses at desktop/mobile widths, without real SendGrid or
participant credentials. Success, duplicate submit, retry, invalid input and expired
link feedback pass. Chrome execution also validates JS syntax; the unrelated local
Homebrew Node binary has a missing ICU library and was not used for acceptance.

Commit tested source before updating DEV, TEST and PROD. No schema, dependencies,
configuration, template, authentication or database changes are needed. Retain
previous source/manifests and runtime configuration; verify installed hashes and
public GET responses. Existing participant data must remain intact. Do not send
real test mail or fabricate participant sessions for deployment acceptance.

## Executed checkpoint — 2026-11-29

Committed application `7256e05368a0879e63959852cb8d0042ababa556` is served in
DEV, TEST and PROD. DEV file-based templates/assets are live without process
restart. TEST has 713 verified candidate files, four running services, 19 isolated
hosted login tests passed, all 80 table fingerprints and private configuration
unchanged. Previous release `7345a71d92cdf71da3435c886e15e39212da5e4c` is retained;
rollback metadata/configuration is in `backups/login-feedback-7256e05368a0`.

PROD verifies 434 Operations files and 32 minimal gateway files on the same
application commit. The three changed frontend files are installed; all four
Operations services and gateway are running. Thirty-six existing CRM/participant/
staff-auth table fingerprints and runtime configuration match. Schema remains
0058. Operations source/configuration backup is
`backups/login-feedback-7256e05368a0-native/source-config-before.tar.gz`; the
previous gateway release is retained. Existing authentication and mail settings
were not changed.

Public GET checks in all three environments return 200 and include the feedback
panel. JavaScript and CSS bytes match the committed source. Local Chrome tests
at 1440/390 px confirm progress, duplicate-submit suppression, focused success,
retained email, retry after a simulated error, invalid-email validation, expired-link
feedback and visible passkey cancellation. No actual email requests or hosted
participant sessions were created by verification. Owner acceptance uses their
normal sign-in flow after reloading the page. This is a pilot checkpoint, not
formal QMS approval.

[Secret-free evidence](../validation/evidence/login-feedback-2026-11-29.json).
