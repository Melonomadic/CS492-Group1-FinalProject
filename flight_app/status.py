"""Flight status lookups backed by the local flight schedule."""
from datetime import date
import json
from pathlib import Path
import re


FLIGHT_DATA = Path(__file__).resolve().parent.parent / "data" / "flights.json"
FLIGHT_NUMBER_PATTERN = re.compile(r"^[A-Z0-9]{2,3}\d{1,4}$", re.IGNORECASE)


def lookup_flight_status(flight_number, departure_date=None):
    """Return a matching flight from the application's schedule, if present."""
    flight_number = flight_number.strip().upper()
    if not FLIGHT_NUMBER_PATTERN.fullmatch(flight_number):
        raise ValueError("Enter a valid flight number, such as UA123.")

    if departure_date:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", departure_date):
            raise ValueError("Enter a valid date in YYYY-MM-DD format.")
        try:
            date.fromisoformat(departure_date)
        except ValueError as error:
            raise ValueError("Enter a valid date in YYYY-MM-DD format.") from error

    with FLIGHT_DATA.open(encoding="utf-8") as file:
        flights = json.load(file)

    return next(
        (
            flight for flight in flights
            if flight["flight_number"].upper() == flight_number
            and (
                not departure_date
                or flight["departure_date"] == departure_date
            )
        ),
        None,
    )
