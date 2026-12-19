"""Adapter: a common reset-delivery interface around smtplib and local logging."""
import os
import smtplib
from email.message import EmailMessage
from flask import current_app


class SMTPMailAdapter:
    def send_reset(self, address, link):
        msg = EmailMessage()
        msg["Subject"] = "Smart Health Tracker password reset"
        msg["From"] = os.getenv("SMTP_FROM", os.getenv("SMTP_USERNAME", "noreply@example.com"))
        msg["To"] = address
        msg.set_content(f"Use this one-time link to reset your password: {link}")
        with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587")), timeout=10) as server:
            server.starttls()
            if os.getenv("SMTP_USERNAME"):
                server.login(os.getenv("SMTP_USERNAME"), os.getenv("SMTP_PASSWORD", ""))
            server.send_message(msg)


class LocalMailAdapter:
    def send_reset(self, address, link):
        if current_app.config["APP_ENV"] == "development":
            current_app.logger.warning("Development password reset link: %s", link)


def mail_adapter():
    return SMTPMailAdapter() if os.getenv("SMTP_HOST") else LocalMailAdapter()
