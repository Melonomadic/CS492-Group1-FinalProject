"""SQLite queries for flight search."""

import sqlite3
from collections.abc import Mapping


def search_flights(
    criteria: Mapping[str, str], connection: sqlite3.Connection
) -> list[sqlite3.Row]:
    """Return flights matching any supplied search criteria.

    The connection must have a ``flights`` table with the project's
    ``flight_number``, ``origin``, ``destination``, ``departure_date``, and
    ``departure_time`` columns and use ``sqlite3.Row`` as its row factory.
    """
    flight_number = criteria.get("flight_number", "").strip().upper()
    origin = criteria.get("origin", "").strip().upper()
    destination = criteria.get("destination", "").strip().upper()
    flight_date = criteria.get("date", "").strip()

    filters = []
    parameters = []
    if flight_number:
        filters.append("UPPER(flight_number) = ?")
        parameters.append(flight_number)
    if origin:
        filters.append("UPPER(origin) = ?")
        parameters.append(origin)
    if destination:
        filters.append("UPPER(destination) = ?")
        parameters.append(destination)
    if flight_date:
        filters.append("departure_date = ?")
        parameters.append(flight_date)
    if not filters:
        raise ValueError(
            "Search requires a flight number, origin airport, or destination airport."
        )

    query = f"""
        SELECT * FROM flights
        WHERE {" AND ".join(filters)}
        ORDER BY departure_date, departure_time
    """

    return connection.execute(query, tuple(parameters)).fetchall()
