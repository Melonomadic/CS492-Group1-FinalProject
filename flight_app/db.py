def search_flights(criteria):
    """Return flights matching the search (S01-T03, logic in db.py in the repo root)."""
    import db as e01_db

    return e01_db.search_flights(criteria, get_db())
