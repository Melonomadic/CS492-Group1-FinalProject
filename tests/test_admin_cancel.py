"""S02-T05: admin cancellation trigger tests."""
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


def test_admin_cancel_shows_email_for_each_traveler(client, monkeypatch):
    for name in ("SMTP_HOST", "SMTP_USERNAME", "SMTP_PASSWORD", "SMTP_FROM"):
        monkeypatch.delenv(name, raising=False)
    book(client, 6, "APPROVE", "first@example.com")
    book(client, 6, "APPROVE", "second@example.com")

    response = client.post("/admin/cancel/6")

    assert response.status_code == 200
    assert b"first@example.com" in response.data
    assert b"second@example.com" in response.data
    assert b"Your Flight Has Been Cancelled" in response.data
    with client.application.app_context():
        assert db.get_flight(6)["status"] == "Cancelled"
