"""Smoke tests. Run with:  pytest"""
import pytest

from flight_app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()


def test_home_page_loads(client):
    assert client.get("/").status_code == 200


def test_flight_status_uses_current_database_status(client):
    from flight_app import db

    with client.application.app_context():
        db.get_db().execute(
            "UPDATE flights SET status = ? WHERE flight_number = ?",
            ("Cancelled", "UA123"),
        )
        db.get_db().commit()

    response = client.get("/status?flight_number=ua123&date=2026-12-14")

    assert response.status_code == 200
    assert b"UA123" in response.data
    assert b"Cancelled" in response.data


def test_flight_status_reports_unknown_flight(client):
    response = client.get("/status?flight_number=ZZ999")

    assert response.status_code == 200
    assert b"No flight found for ZZ999" in response.data



def test_search_by_flight_number(client):
    response = client.get("/search?flight_number=UA123")
    assert response.status_code == 200
    assert b"UA123" in response.data
    assert b"AA456" not in response.data


def test_search_by_route(client):
    response = client.get("/search?origin=dfw&destination=ord&date=2026-12-14")
    assert response.status_code == 200
    assert b"UA123" in response.data
    assert b"AA456" not in response.data


def test_search_by_origin(client):
    response = client.get("/search?origin=dfw")
    assert response.status_code == 200
    assert b"UA123" in response.data
    assert b"AA456" in response.data
    assert b"DL789" not in response.data


def test_search_by_destination(client):
    response = client.get("/search?destination=dfw")
    assert response.status_code == 200
    assert b"DL789" in response.data
    assert b"UA455" in response.data
    assert b"UA123" not in response.data


def test_empty_search_shows_error(client):
    response = client.get("/search")
    assert response.status_code == 400
    assert b"Enter a flight number" in response.data


def test_book_page_loads(client):
    assert client.get("/book/1").status_code == 200


def test_unknown_flight_is_404(client):
    assert client.get("/book/9999").status_code == 404
