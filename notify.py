import os
import smtplib
from email.mime.text import MIMEText


def send_sms(message: str) -> bool:
    """Send SMS via Twilio (preferred), email-to-SMS gateway, or alert email."""
    twilio_sid = os.environ.get("TWILIO_ACCOUNT_SID")
    twilio_token = os.environ.get("TWILIO_AUTH_TOKEN")
    twilio_from = os.environ.get("TWILIO_PHONE_NUMBER")
    phone = os.environ.get("ALERT_PHONE_NUMBER", "+18394328004")

    sent = False
    if twilio_sid and twilio_token and twilio_from:
        sent = _send_twilio(message, twilio_sid, twilio_token, twilio_from, phone) or sent

    gateway = os.environ.get("SMS_GATEWAY")
    if gateway:
        sent = _send_email_sms(message, phone, gateway) or sent

    alert_email = os.environ.get("ALERT_EMAIL", "ruberbucket@gmail.com")
    if alert_email:
        emailed = _send_alert_email(message, alert_email)
        sent = emailed or sent
        if emailed:
            print(f"Alert emailed to {alert_email}")

    if not sent:
        print("No SMS/email method configured. Set Twilio, SMS_GATEWAY, or Gmail SMTP.")
        print(f"ALERT_PENDING for {alert_email}:")
        print(message)
        # Always emit a machine-readable marker so the agent timer can forward via Gmail MCP
        print("ALERT_NEEDS_FORWARD")
    return sent


def _send_alert_email(message: str, to_addr: str) -> bool:
    """Send plain-text alert email via Gmail SMTP when app password is set."""
    gmail_user = os.environ.get("GMAIL_USER")
    gmail_pass = os.environ.get("GMAIL_APP_PASSWORD")
    if not gmail_user or not gmail_pass:
        print(f"Gmail SMTP not configured. Would email {to_addr}: {message[:200]}...")
        return False

    msg = MIMEText(message)
    msg["Subject"] = "SpaceX Form 144 Alert"
    msg["From"] = gmail_user
    msg["To"] = to_addr

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_user, gmail_pass)
        server.send_message(msg)
    return True


def _send_twilio(message, sid, token, from_number, to_number):
    from twilio.rest import Client

    client = Client(sid, token)
    client.messages.create(body=message[:1600], from_=from_number, to=to_number)
    return True


def _send_email_sms(message, phone, gateway):
    """Send via carrier email-to-SMS gateway (e.g. vtext.com for Verizon MVNO)."""
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]

    to_addr = f"{digits}@{gateway}"
    gmail_user = os.environ.get("GMAIL_USER")
    gmail_pass = os.environ.get("GMAIL_APP_PASSWORD")

    if not gmail_user or not gmail_pass:
        print(f"Gmail not configured. Would email {to_addr}: {message}")
        return False

    msg = MIMEText(message)
    msg["Subject"] = "Stock Alert"
    msg["From"] = gmail_user
    msg["To"] = to_addr

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_user, gmail_pass)
        server.send_message(msg)
    return True
