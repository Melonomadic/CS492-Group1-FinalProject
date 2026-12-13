"""Flight status lookups backed by the local flight schedule."""
from datetime import date
import re

from . import db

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

    return db.get_flight_by_number(flight_number, departure_date)
