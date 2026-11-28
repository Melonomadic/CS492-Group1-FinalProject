"""Flask application factory for the Airline Reservation System."""
import os

from flask import Flask

from . import db
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        # Change SECRET_KEY on Render with an environment variable.
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get(
            "DATABASE_PATH", os.path.join(app.instance_path, "flights.db")
        ),
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    # Render's free tier wipes the SQLite file when the app restarts,
    # so we rebuild the tables and reload the sample flights at startup.
    with app.app_context():
        db.init_db()

    app.register_blueprint(bp)
    return app
