"""Smoke tests. Run with:  pytest"""
import pytest

from flight_app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()


def test_home_page_loads(client):
    assert client.get("/").status_code == 200


def test_search_shows_flights(client):
    response = client.get("/search")
    assert response.status_code == 200
    assert b"UA123" in response.data


def test_book_page_loads(client):
    assert client.get("/book/1").status_code == 200


def test_unknown_flight_is_404(client):
    assert client.get("/book/9999").status_code == 404
