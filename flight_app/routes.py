"""Page routes for the Airline Reservation System."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from . import db
from .validation import validate_search

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    """Home page with the flight search form (E01)."""
    return render_template("index.html", form={})


@bp.route("/search")
def search():
    """Validate the search and show matching flights (E01)."""
    criteria, errors = validate_search(request.args)
    if errors:
        for message in errors:
            flash(message, "error")
        return render_template("index.html", form=criteria), 400
    flights = db.search_flights(criteria)
    return render_template("results.html", flights=flights, criteria=criteria)


@bp.route("/book/<int:flight_id>", methods=["GET", "POST"])
def book(flight_id):
    """Purchase form for a selected flight (E02)."""
    flight = db.get_flight(flight_id)
    if flight is None:
        abort(404)

    if request.method == "POST":
        # TODO S01-T04 to S01-T07 (Keith):
        #   - validate traveler information
        #   - payment: use a mock "payment approved" step or Stripe test mode.
        #     Never store real card numbers.
        #   - on success, insert a row into `reservations`, reduce
        #     seats_available, and redirect to the confirmation page
        flash("Booking is not built yet (S01-T04 to S01-T07).", "info")
        return redirect(url_for("main.book", flight_id=flight_id))

    return render_template("book.html", flight=flight)
