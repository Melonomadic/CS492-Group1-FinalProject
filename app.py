"""Entry point for the Airline Reservation System.

Render (and gunicorn) look for the `app` object in this file:
    gunicorn app:app

To run locally:
    python app.py
"""
from flight_app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
