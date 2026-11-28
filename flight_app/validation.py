"""Input validation for the flight search form.

Kept separate from the routes and templates so it can be unit tested
without running the website (Sprint 2 is testing).
"""


def validate_search(form):
    """Check the search form input.

    Args:
        form: dict-like with keys flight_number, origin, destination, date.

    Returns:
        (criteria, errors) where criteria is a dict of cleaned values
        (stripped, airport codes upper-cased) and errors is a list of
        messages to show the traveler. An empty errors list means valid.

    TODO S01-T02 (Shelton): move the checks from the Tkinter version here.
      - E01 allows EITHER a flight number, OR a date plus 'from' and 'to'
        airports, so don't require every field.
      - Flight number format (e.g., UA123)
      - Airport codes are 3 letters (e.g., DFW)
      - Date is YYYY-MM-DD and not in the past
    """
    criteria = {
        "flight_number": form.get("flight_number", "").strip().upper(),
        "origin": form.get("origin", "").strip().upper(),
        "destination": form.get("destination", "").strip().upper(),
        "date": form.get("date", "").strip(),
    }
    errors = []
    return criteria, errors
