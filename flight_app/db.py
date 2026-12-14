
"""SQLite database setup and queries for the Airline Reservation System."""
import json
import os
import sqlite3

from flask import current_app, g

SAMPLE_DATA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "flights.json",
)

SCHEMA = """
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS reservations;
DROP TABLE IF EXISTS flights;

CREATE TABLE flights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number TEXT NOT NULL,
    airline TEXT NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_date TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    arrival_time TEXT NOT NULL,
    price REAL NOT NULL,
    seats_available INTEGER NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_id INTEGER NOT NULL REFERENCES flights(id),
    traveler_name TEXT NOT NULL,
    traveler_email TEXT NOT NULL,
    payment_reference TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL REFERENCES reservations(id),
    flight_id INTEGER NOT NULL REFERENCES flights(id),
    amount REAL NOT NULL,
    payment_reference TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    """Create tables and load sample flights."""
    conn = get_db()
    conn.executescript(SCHEMA)

    with open(SAMPLE_DATA, encoding="utf-8") as file:
        flights = json.load(file)

    conn.executemany(
        """INSERT INTO flights (
            flight_number, airline, origin, destination,
            departure_date, departure_time, arrival_time,
            price, seats_available, status
        )
        VALUES (
            :flight_number, :airline, :origin, :destination,
            :departure_date, :departure_time, :arrival_time,
            :price, :seats_available, :status
        )""",
        flights,
    )
    conn.commit()


def init_app(app):
    app.teardown_appcontext(close_db)


def get_flight(flight_id):
    return get_db().execute(
        "SELECT * FROM flights WHERE id = ?",
        (flight_id,),
    ).fetchone()


def get_flight_by_number(flight_number, departure_date=None):
    """Retrieve a flight by number and, when provided, departure date."""
    query = "SELECT * FROM flights WHERE UPPER(flight_number) = ?"
    parameters = [flight_number.upper()]
    if departure_date:
        query += " AND departure_date = ?"
        parameters.append(departure_date)

    return get_db().execute(query, parameters).fetchone()


def search_flights(criteria):
    """Preserve the existing E01 flight search."""
    import db as e01_db

    return e01_db.search_flights(criteria, get_db())


def create_reservation(flight_id, traveler_name,
                       traveler_email, payment_reference):
    """Create a reservation and record its sale atomically."""
    conn = get_db()

    try:
        conn.execute("BEGIN IMMEDIATE")

        flight = conn.execute(
            """SELECT price, seats_available, status
               FROM flights WHERE id = ?""",
            (flight_id,),
        ).fetchone()

        if flight is None:
            raise ValueError("Flight does not exist.")

        if flight["status"].lower() == "cancelled":
            raise ValueError("This flight has been cancelled.")

        if flight["seats_available"] < 1:
            raise ValueError("No seats are available.")

        price = float(flight["price"])

        cursor = conn.execute(
            """INSERT INTO reservations (
                flight_id, traveler_name,
                traveler_email, payment_reference
            ) VALUES (?, ?, ?, ?)""",
            (
                flight_id,
                traveler_name,
                traveler_email,
                payment_reference,
            ),
        )

        reservation_id = cursor.lastrowid

        conn.execute(
            """UPDATE flights
               SET seats_available = seats_available - 1
               WHERE id = ?""",
            (flight_id,),
        )

        conn.execute(
            """INSERT INTO sales (
                reservation_id, flight_id,
                amount, payment_reference, status
            ) VALUES (?, ?, ?, ?, ?)""",
            (
                reservation_id,
                flight_id,
                price,
                payment_reference,
                "COMPLETED",
            ),
        )

        conn.commit()
        return reservation_id

    except Exception:
        conn.rollback()
        raise


def get_reservation(reservation_id):
    """Retrieve reservation and flight details."""
    return get_db().execute(
        """SELECT r.*, f.flight_number, f.airline,
                  f.origin, f.destination, f.departure_date,
                  f.departure_time, f.price
           FROM reservations r
           JOIN flights f ON r.flight_id = f.id
           WHERE r.id = ?""",
        (reservation_id,),
    ).fetchone()

def get_cancelled_flight_travelers(flight_id):
    """Return travelers who reserved seats on a cancelled flight."""
    connection = get_db()

    return connection.execute(
        """
        SELECT
            r.id AS reservation_id,
            r.traveler_name,
            r.traveler_email,
            f.id AS flight_id,
            f.flight_number,
            f.airline,
            f.origin,
            f.destination,
            f.departure_date,
            f.departure_time,
            f.status
        FROM reservations AS r
        JOIN flights AS f ON r.flight_id = f.id
        WHERE f.id = ?
          AND LOWER(f.status) = 'cancelled'
        ORDER BY r.id
        """,
        (flight_id,),
    ).fetchall()


def get_all_flights():
    """Return every flight, for the admin cancellation page."""
    return get_db().execute(
        "SELECT * FROM flights ORDER BY departure_date, flight_number"
    ).fetchall()


def cancel_flight(flight_id):
    """Mark a flight as cancelled."""
    conn = get_db()
    conn.execute(
        "UPDATE flights SET status = 'Cancelled' WHERE id = ?",
        (flight_id,),
    )
    conn.commit()


