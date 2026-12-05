"""SQLite queries for flight search."""

import sqlite3
from collections.abc import Mapping


def search_flights(
    criteria: Mapping[str, str], connection: sqlite3.Connection
) -> list[sqlite3.Row]:
    """Return flights matching the flight number or route/date criteria.

    The connection must have a ``flights`` table with the project's
    ``flight_number``, ``origin``, ``destination``, ``departure_date``, and
    ``departure_time`` columns and use ``sqlite3.Row`` as its row factory.
    """
    flight_number = criteria.get("flight_number", "").strip().upper()
    if flight_number:
        query = """
            SELECT * FROM flights
            WHERE UPPER(flight_number) = ?
            ORDER BY departure_date, departure_time
        """
        parameters = (flight_number,)
    else:
        origin = criteria.get("origin", "").strip().upper()
        destination = criteria.get("destination", "").strip().upper()
        flight_date = criteria.get("date", "").strip()
        if not origin or not destination or not flight_date:
            raise ValueError(
                "Search requires a flight number or a date and both airports."
            )

        query = """
            SELECT * FROM flights
            WHERE departure_date = ?
              AND UPPER(origin) = ?
              AND UPPER(destination) = ?
            ORDER BY departure_date, departure_time
        """
        parameters = (flight_date, origin, destination)

    return connection.execute(query, parameters).fetchall()
