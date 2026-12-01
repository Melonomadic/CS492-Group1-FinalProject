"""Validation for flight search criteria."""

import re
from collections.abc import Mapping
from datetime import date


_FLIGHT_NUMBER_PATTERN = re.compile(r"[A-Z]{2}\d{1,4}[A-Z]?", re.IGNORECASE)
_AIRPORT_CODE_PATTERN = re.compile(r"[A-Z]{3}", re.IGNORECASE)


def validate_search(form: Mapping[str, str]) -> list[str]:
    """Return validation errors for either search mode.

    A flight number is a complete search by itself. Otherwise, a date and
    distinct origin and destination airport codes are required.
    """
    flight_number = form.get("flight_number", "").strip()
    if flight_number:
        if not _FLIGHT_NUMBER_PATTERN.fullmatch(flight_number):
            return [
                "Flight number must be two letters followed by 1-4 digits "
                "with an optional trailing letter (for example, UA123)."
            ]
        return []

    origin = form.get("origin", "").strip()
    destination = form.get("destination", "").strip()
    flight_date = form.get("date", "").strip()
    if not any((origin, destination, flight_date)):
        return [
            "Enter a flight number or a date and both departure and "
            "destination airports."
        ]

    errors = []
    if not origin:
        errors.append("Enter a departure airport.")
    elif not _AIRPORT_CODE_PATTERN.fullmatch(origin):
        errors.append("Departure airport must be a 3-letter code (for example, DFW).")

    if not destination:
        errors.append("Enter a destination airport.")
    elif not _AIRPORT_CODE_PATTERN.fullmatch(destination):
        errors.append(
            "Destination airport must be a 3-letter code (for example, DFW)."
        )

    parsed_date = None
    if not flight_date:
        errors.append("Enter a flight date.")
    else:
        try:
            parsed_date = date.fromisoformat(flight_date)
        except ValueError:
            errors.append("Flight date must be a valid date in YYYY-MM-DD format.")
        else:
            if parsed_date.isoformat() != flight_date:
                errors.append("Flight date must be a valid date in YYYY-MM-DD format.")
            elif parsed_date < date.today():
                errors.append("Flight date cannot be in the past.")

    if (
        origin
        and destination
        and _AIRPORT_CODE_PATTERN.fullmatch(origin)
        and _AIRPORT_CODE_PATTERN.fullmatch(destination)
        and origin.upper() == destination.upper()
    ):
        errors.append("Departure and destination airports must be different.")

    return errors
