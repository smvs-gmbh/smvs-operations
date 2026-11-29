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
