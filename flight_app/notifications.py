
"""Automated flight cancellation email notifications."""

import os
import smtplib
from email.message import EmailMessage

from . import db
from .emails import generate_cancellation_email

def send_email(recipient, subject, body):
    """Send an individual email using configured SMTP settings."""
    host = os.environ.get("SMTP_HOST")
    username = os.environ.get("SMTP_USERNAME")
    password = os.environ.get("SMTP_PASSWORD")
    sender = os.environ.get("SMTP_FROM")

    if not all((host, username, password, sender)):
        raise RuntimeError("Email SMTP settings are incomplete.")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(body)

    port = int(os.environ.get("SMTP_PORT", "587"))

    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.starttls()
        smtp.login(username, password)
        smtp.send_message(message)


def smtp_configured():
    """True when all the email server settings are set."""
    return all(
        os.environ.get(name)
        for name in ("SMTP_HOST", "SMTP_USERNAME", "SMTP_PASSWORD", "SMTP_FROM")
    )


def build_cancellation_email(traveler, rebooking_link=None):
    """Build a cancellation notification using the S02-T06 template."""
    link = rebooking_link or os.environ.get("REBOOKING_URL", "our flight search page")
    phone = os.environ.get("AIRLINE_PHONE", "1-800-555-0100")

    return generate_cancellation_email(
        traveler["traveler_name"],
        traveler["flight_number"],
        traveler["origin"],
        traveler["destination"],
        f"{traveler['departure_date']} {traveler['departure_time']}",
        traveler["airline"],
        phone,
        link,
    )


def preview_cancellation_emails(flight_id, rebooking_link=None):
    """Return the emails that would go to each traveler on a cancelled flight."""
    previews = []
    for traveler in db.get_cancelled_flight_travelers(flight_id):
        subject, body = build_cancellation_email(traveler, rebooking_link)
        previews.append(
            {"to": traveler["traveler_email"], "subject": subject, "body": body}
        )
    return previews

def send_cancellation_notifications(flight_id, rebooking_link=None):
    """Send cancellation emails to all travelers on a cancelled flight."""
    travelers = db.get_cancelled_flight_travelers(flight_id)

    results = {
        "flight_id": flight_id,
        "recipients_found": len(travelers),
        "sent": 0,
        "failed": 0,
        "errors": [],
    }

    for traveler in travelers:
        subject, body = build_cancellation_email(traveler, rebooking_link)

        try:
            send_email(
                traveler["traveler_email"],
                subject,
                body,
            )
            results["sent"] += 1

        except Exception as error:
            results["failed"] += 1
            results["errors"].append(
                {
                    "reservation_id": traveler["reservation_id"],
                    "error": str(error),
                }
            )

    return results
