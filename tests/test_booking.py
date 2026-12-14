"""S02-T09: booking workflow tests."""
import pytest

from flight_app import create_app, db


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()


def book(client, flight_id, payment_code, email="traveler@example.com"):
    return client.post(
        f"/book/{flight_id}",
        data={
            "traveler_name": "Test Traveler",
            "traveler_email": email,
            "payment_code": payment_code,
        },
        follow_redirects=True,
    )


def test_approved_payment_shows_confirmation(client):
    response = book(client, 6, "APPROVE")

    assert response.status_code == 200
    assert b"Reservation Successful!" in response.data
    assert b"traveler@example.com" in response.data


def test_declined_payment_creates_no_reservation(client):
    response = book(client, 6, "WRONG")

    assert b"Payment declined" in response.data
    with client.application.app_context():
        assert db.get_reservation(1) is None
