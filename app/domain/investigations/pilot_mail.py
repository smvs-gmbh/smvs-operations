"""Deliver individual pilot messages through capture or controlled TEST SendGrid."""

import smtplib
from email.message import EmailMessage

from app.alert_desk.settings import mail_origin


def deliver(email, subject, body):
    from app.alert_desk.mail_settings import MailSettings

    settings = MailSettings()
    if settings.alert_desk_mail_mode == "sendgrid":
        from app.domain.investigations.mail_delivery import send

        return send(settings, email, subject, body)
    if settings.environment == "production":
        raise ValueError("Configure production Alert Desk delivery before sending.")
    message = EmailMessage()
    message["From"] = f"SMVS Alert Desk TEST <{settings.alert_desk_mail_from}>"
    message["To"] = email
    message["Subject"] = subject
    message.set_content(body)
    with smtplib.SMTP("127.0.0.1", 11025, timeout=4) as smtp:
        smtp.send_message(message, to_addrs=[email])


def send_access(email, token):
    deliver(
        email,
        "SMVS Alert Desk | Invitation",
        f"Open your organisation’s Alert Desk: {mail_origin()}/alerts/access#{token}\n\n"
        "The invitation expires after 24 hours. You will receive a separate code to confirm your email address. Then add a passkey to complete setup. Future sign-ins require a passkey.\n\n"
        "Kind regards,\nSMVS",
    )


def send_code(email, code):
    deliver(
        email,
        "SMVS Alert Desk | Verification code",
        f"Your Alert Desk verification code is {code}. It expires in 10 minutes.\n\n"
        "If you did not request access, you can ignore this email.",
    )


def send_case_update(email, alert_reference, identifier):
    deliver(
        email,
        "SMVS Alert Desk | Case update",
        f"SMVS has posted an update for alert {alert_reference}.\n\n"
        f"Open the case to review the current instructions: {mail_origin()}/alerts/{identifier}\n\n"
        "Kind regards,\nSMVS",
    )


def send_response_request(email, reference, identifier, due_on):
    deliver(
        email,
        "SMVS Alert Desk | Findings requested",
        f"Please share your findings or a progress update for alert {reference} by {due_on}.\n\n"
        f"Open your case: {mail_origin()}/alerts/{identifier}\n\n"
        "If your session has expired, open a valid invitation or contact SMVS to renew access.\n\n"
        "Kind regards,\nSMVS",
    )


def send_response_reminder(email, cases):
    items = "\n".join(
        f"- {reference} ({role}, due {due_on}): {mail_origin()}/alerts/{identifier}"
        for reference, role, due_on, identifier in cases
    )
    deliver(
        email,
        "SMVS Alert Desk | Overdue responses",
        f"Please share your findings or a progress update for these alerts:\n\n{items}\n\n"
        "If your session has expired, open a valid invitation or contact SMVS to renew access.\n\n"
        "Kind regards,\nSMVS",
    )


def send_signin(email, token):
    deliver(email, "SMVS Alert Desk | Sign-in link",
        f"Use this link to sign in to Alert Desk: {mail_origin()}/alerts/login#{token}\n\n"
        "This personal sign-in link can be used once and expires in 15 minutes.\n"
        "Open the link and select “Open Alert Desk” on the page. If you did not request it, ignore this email.\n\n"
        "Kind regards,\nSMVS")
