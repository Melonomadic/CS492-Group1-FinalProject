# Running the Airline Reservation System

## Run it on your computer

1. Install Python 3.12 (3.10 or newer works).
2. Open a terminal in the project folder and create a virtual environment:
   ```
   python -m venv .venv
   ```
3. Activate it:
   - Windows: `.venv\Scripts\activate`
   - Mac/Linux: `source .venv/bin/activate`
4. Install the packages:
   ```
   pip install -r requirements.txt
   ```
5. Start the app:
   ```
   python app.py
   ```
6. Open http://127.0.0.1:5000 in your browser.

The database (SQLite) is created automatically in the `instance/` folder and
loaded with the sample flights in `data/flights.json` every time the app starts.

## Run the tests

```
pytest
```

## Live version (Render)

The app is deployed on Render's free tier from the `main` branch. Every merge
to `main` redeploys it automatically.

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

Note: on the free tier the app goes to sleep when it isn't used, so the first
page load can take up to a minute. When it restarts, the database resets to
the sample flights, so test bookings don't persist. Moving to a hosted
database is planned for Sprint 2.

Alec was here for the walkthrough. Hello!

## Project layout

```
app.py                  entry point (gunicorn app:app)
flight_app/
  __init__.py           creates the Flask app
  routes.py             page routes (search, results, booking)
  validation.py         search form validation (S01-T02)
  db.py                 database setup and queries (S01-T03 filtering)
  templates/            HTML pages
  static/style.css      styling
data/flights.json       sample flights loaded at startup
tests/                  pytest tests
```

## Who owns what in Sprint 1

| Task | Owner | Where |
|---|---|---|
| S01-T01 Search form | Shelton | `templates/index.html` |
| S01-T02 Search validation | Shelton | `validation.py` |
| S01-T03 Search filtering | Shelton | `db.py` → `search_flights()` |
| S01-T04 to S01-T07 Booking and mock payment | Keith | `routes.py` → `book()`, `templates/book.html` |
