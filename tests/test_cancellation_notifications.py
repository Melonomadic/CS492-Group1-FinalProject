
"""Tests for flight cancellation notifications."""

import pytest

from flight_app import create_app, db
from flight_app.notifications import send_cancellation_notifications


@pytest.fixture
def app(tmp_path):
    application = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "cancellation_test.db"),
    })
    return application


def add_reservation(app, email="traveler@example.com"):
    """Insert a test reservation for flight 1."""
    with app.app_context():
        connection = db.get_db()

        connection.execute(
            """
            INSERT INTO reservations
                (flight_id, traveler_name, traveler_email,
                 payment_reference)
            VALUES (?, ?, ?, ?)
            """,
            (1, "Test Traveler", email, "TEST-PAYMENT"),
        )
        connection.commit()


def cancel_flight(app):
    """Mark flight 1 as cancelled."""
    with app.app_context():
        connection = db.get_db()
        connection.execute(
            "UPDATE flights SET status = 'Cancelled' WHERE id = ?",
            (1,),
        )
        connection.commit()


def test_cancelled_flight_returns_travelers(app):
    add_reservation(app)
    cancel_flight(app)

    with app.app_context():
        travelers = db.get_cancelled_flight_travelers(1)

    assert len(travelers) == 1
    assert travelers[0]["traveler_name"] == "Test Traveler"
    assert travelers[0]["traveler_email"] == "traveler@example.com"


def test_non_cancelled_flight_returns_no_travelers(app):
    add_reservation(app)

    with app.app_context():
        travelers = db.get_cancelled_flight_travelers(1)

    assert len(travelers) == 0


def test_notification_is_sent_to_each_traveler(app, monkeypatch):
    add_reservation(app, "first@example.com")
    add_reservation(app, "second@example.com")
    cancel_flight(app)

    sent_emails = []

    def fake_send_email(recipient, subject, body):
        sent_emails.append({
            "recipient": recipient,
            "subject": subject,
            "body": body,
        })

    monkeypatch.setattr(
        "flight_app.notifications.send_email",
        fake_send_email,
    )

    with app.app_context():
        result = send_cancellation_notifications(1)

    assert result["recipients_found"] == 2
    assert result["sent"] == 2
    assert result["failed"] == 0
    assert len(sent_emails) == 2


def test_no_emails_sent_for_active_flight(app, monkeypatch):
    add_reservation(app)

    sent_emails = []

    def fake_send_email(recipient, subject, body):
        sent_emails.append(recipient)

    monkeypatch.setattr(
        "flight_app.notifications.send_email",
        fake_send_email,
    )

    with app.app_context():
        result = send_cancellation_notifications(1)

    assert result["recipients_found"] == 0
    assert result["sent"] == 0
    assert len(sent_emails) == 0


def test_failed_email_does_not_stop_other_notifications(
    app, monkeypatch
):
    add_reservation(app, "first@example.com")
    add_reservation(app, "second@example.com")
    cancel_flight(app)

    successful_emails = []

    def fake_send_email(recipient, subject, body):
        if recipient == "first@example.com":
            raise RuntimeError("Simulated email failure")

        successful_emails.append(recipient)

    monkeypatch.setattr(
        "flight_app.notifications.send_email",
        fake_send_email,
    )

    with app.app_context():
        result = send_cancellation_notifications(1)

    assert result["recipients_found"] == 2
    assert result["sent"] == 1
    assert result["failed"] == 1
    assert successful_emails == ["second@example.com"]
