"""
Shared email sending utility.

Centralises the SMTP connection logic and message assembly so that
individual notification functions only define their content.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(config, recipient, subject, html_content, text_content):
    """
    Send an email with both HTML and plain-text parts.

    Args:
        config: dict with keys SMTP_SERVER, SMTP_PORT, SENDER_EMAIL,
                SENDER_PASSWORD, SENDER_NAME.
        recipient: email address string.
        subject: email subject line.
        html_content: full HTML body string.
        text_content: plain-text fallback string.

    Returns:
        True on success, False on failure.
    """
    if not recipient:
        return False

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{config['SENDER_NAME']} <{config['SENDER_EMAIL']}>"
        msg['To'] = recipient

        msg.attach(MIMEText(text_content, 'plain'))
        msg.attach(MIMEText(html_content, 'html'))

        with smtplib.SMTP(config['SMTP_SERVER'], config['SMTP_PORT']) as server:
            server.starttls()
            server.login(config['SENDER_EMAIL'], config['SENDER_PASSWORD'])
            server.send_message(msg)

        return True

    except Exception as e:
        print(f"Email send failed ({recipient}): {e}")
        return False
