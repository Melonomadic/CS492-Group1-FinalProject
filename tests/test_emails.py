from flight_app.emails import generate_cancellation_email


def test_generate_cancellation_email_includes_flight_and_rebooking_details():
    subject, body = generate_cancellation_email(
        "Alex Passenger",
        "UA123",
        "DFW",
        "ORD",
        "2026-12-14 08:15",
        "Example Air",
        "1-800-555-0100",
        "https://example.com/rebook",
    )

    assert subject == "Important: Your Flight Has Been Cancelled"
    assert "Hello Alex Passenger," in body
    assert "Flight Number: UA123" in body
    assert "Departure: DFW" in body
    assert "Arrival: ORD" in body
    assert "Scheduled Departure: 2026-12-14 08:15" in body
    assert "https://example.com/rebook" in body
    assert "Customer Service: 1-800-555-0100" in body
