"""SQLite database setup and queries.

Sprint 1 uses SQLite. The database is rebuilt from data/flights.json every
time the app starts, so reservations made on the live site reset when Render
restarts the app. Moving to Render PostgreSQL is a Sprint 2 candidate.
"""
import json
import os
import sqlite3

from flask import current_app, g

SAMPLE_DATA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "flights.json"
)

SCHEMA = """
DROP TABLE IF EXISTS reservations;
DROP TABLE IF EXISTS flights;

CREATE TABLE flights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number TEXT NOT NULL,
    airline TEXT NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_date TEXT NOT NULL,   -- YYYY-MM-DD
    departure_time TEXT NOT NULL,   -- HH:MM
    arrival_time TEXT NOT NULL,     -- HH:MM
    price REAL NOT NULL,
    seats_available INTEGER NOT NULL,
    status TEXT NOT NULL            -- On Time, Delayed, Cancelled
);

CREATE TABLE reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_id INTEGER NOT NULL REFERENCES flights(id),
    traveler_name TEXT NOT NULL,
    traveler_email TEXT NOT NULL,
    payment_reference TEXT,         -- never store real card numbers
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    """Create the tables and load the sample flights."""
    conn = get_db()
    conn.executescript(SCHEMA)
    with open(SAMPLE_DATA, encoding="utf-8") as f:
        flights = json.load(f)
    conn.executemany(
        """INSERT INTO flights (flight_number, airline, origin, destination,
               departure_date, departure_time, arrival_time, price,
               seats_available, status)
           VALUES (:flight_number, :airline, :origin, :destination,
               :departure_date, :departure_time, :arrival_time, :price,
               :seats_available, :status)""",
        flights,
    )
    conn.commit()


def init_app(app):
    app.teardown_appcontext(close_db)


def get_flight(flight_id):
    return get_db().execute("SELECT * FROM flights WHERE id = ?", (flight_id,)).fetchone()


def search_flights(criteria):
    """Return flights matching the search criteria.

    TODO S01-T03 (Shelton): filter by the criteria the traveler entered.
    E01 acceptance criteria: search by flight number, OR by date plus
    'from' and 'to' airports. `criteria` is the cleaned dict returned by
    validation.validate_search().

    Placeholder: returns every flight so the results page has something to show.
    """
    return get_db().execute(
        "SELECT * FROM flights ORDER BY departure_date, departure_time"
    ).fetchall()
