
"""Automated flight cancellation email notifications."""

import os
import smtplib
from email.message import EmailMessage

from . import db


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


def build_cancellation_email(traveler):
    """Build a cancellation notification for one traveler."""
    subject = (
        f"Flight {traveler['flight_number']} "
        "Cancellation Notification"
    )

    rebooking_link = os.environ.get(
        "REBOOKING_URL",
        "https://example.com/rebooking",
    )

    airline_phone = os.environ.get(
        "AIRLINE_PHONE",
        "Contact the airline for assistance.",
    )

    body = f"""
Hello {traveler['traveler_name']},

We are contacting you to inform you that your flight has been cancelled.

Flight: {traveler['flight_number']}
From: {traveler['origin']}
To: {traveler['destination']}
Departure date: {traveler['departure_date']}
Departure time: {traveler['departure_time']}

We apologize for the inconvenience.

To review rebooking options, visit:
{rebooking_link}

For assistance, contact the airline:
{airline_phone}

Thank you,
Airline Reservation System
"""

    return subject, body.strip()


def send_cancellation_notifications(flight_id):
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
        subject, body = build_cancellation_email(traveler)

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
