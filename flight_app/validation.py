"""Connects the E01 search validation (validation.py in the repo root,
S01-T02) to the Flask app."""
import validation as e01_validation


def validate_search(form):
    """Return (criteria, errors) for the search routes."""
    criteria = {
        "flight_number": form.get("flight_number", "").strip().upper(),
        "origin": form.get("origin", "").strip().upper(),
        "destination": form.get("destination", "").strip().upper(),
        "date": form.get("date", "").strip(),
    }
    return criteria, e01_validation.validate_search(form)
