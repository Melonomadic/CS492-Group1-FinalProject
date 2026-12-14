
"""Page routes for the Airline Reservation System."""
import re
import secrets

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from . import db, notifications
from .status import lookup_flight_status
from .validation import validate_search

bp = Blueprint("main", __name__)


def verify_payment(payment_code, amount):
    """
    Simulated payment processor for Sprint 1.

    Never accepts or stores actual card numbers.
    """
    if amount <= 0:
        return False, None

    if payment_code == "APPROVE":
        payment_reference = (
            "TEST-" + secrets.token_hex(8).upper()
        )
        return True, payment_reference

    return False, None


@bp.route("/")
def index():
    """Home page with flight search form (E01)."""
    return render_template("index.html", form={})


@bp.route("/search")
def search():
    """Validate search and display matching flights (E01)."""
    criteria, errors = validate_search(request.args)

    if errors:
        for message in errors:
            flash(message, "error")

        return render_template(
            "index.html", form=criteria
        ), 400

    flights = db.search_flights(criteria)

    return render_template(
        "results.html",
        flights=flights,
        criteria=criteria,
    )


@bp.route("/status")
def flight_status():
    """Look up a flight's status in the local schedule."""
    flight_number = request.args.get("flight_number", "")
    departure_date = request.args.get("date", "").strip()

    try:
        flight = lookup_flight_status(flight_number, departure_date or None)
    except ValueError as error:
        flash(str(error), "error")
        return render_template("index.html", form=request.args), 400

    return render_template(
        "status.html",
        flight=flight,
        flight_number=flight_number.strip().upper(),
    )


@bp.route("/book/<int:flight_id>", methods=["GET", "POST"])
def book(flight_id):
    """S01-T04 through S01-T07: Flight booking and payment."""

    flight = db.get_flight(flight_id)

    if flight is None:
        abort(404)

    if request.method == "POST":

        # S01-T04: Validate traveler information.
        traveler_name = request.form.get(
            "traveler_name", ""
        ).strip()

        traveler_email = request.form.get(
            "traveler_email", ""
        ).strip()

        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not traveler_name or len(traveler_name) > 100:
            flash("Enter a valid traveler name.", "error")
            return render_template(
                "book.html", flight=flight
            ), 400

        if not re.fullmatch(email_pattern, traveler_email):
            flash("Enter a valid email address.", "error")
            return render_template(
                "book.html", flight=flight
            ), 400

        if flight["status"].lower() == "cancelled":
            flash("This flight is cancelled.", "error")
            return redirect(
                url_for("main.book", flight_id=flight_id)
            )

        if flight["seats_available"] < 1:
            flash("No seats are available.", "error")
            return redirect(
                url_for("main.book", flight_id=flight_id)
            )

        # S01-T05: Verify payment.
        payment_code = request.form.get(
            "payment_code", ""
        ).strip().upper()

        payment_approved, payment_reference = verify_payment(
            payment_code,
            float(flight["price"]),
        )

        # S01-T06: Reject invalid payment.
        if not payment_approved:
            flash(
                "Payment declined. No reservation was created.",
                "error",
            )
            return redirect(
                url_for("main.book", flight_id=flight_id)
            )

        # S01-T07: Create reservation and record sale.
        try:
            reservation_id = db.create_reservation(
                flight_id,
                traveler_name,
                traveler_email,
                payment_reference,
            )

        except ValueError as error:
            flash(str(error), "error")
            return redirect(
                url_for("main.book", flight_id=flight_id)
            )

        except Exception:
            flash(
                "Unable to complete reservation. Please try again.",
                "error",
            )
            return redirect(
                url_for("main.book", flight_id=flight_id)
            )

        return redirect(
            url_for(
                "main.confirmation",
                reservation_id=reservation_id,
            )
        )

    return render_template("book.html", flight=flight)


@bp.route("/confirmation/<int:reservation_id>")
def confirmation(reservation_id):
    """Display successful reservation confirmation."""
    reservation = db.get_reservation(reservation_id)

    if reservation is None:
        abort(404)

    return render_template(
        "confirmation.html",
        reservation=reservation,
    )


@bp.route("/admin/cancel")
def admin_flights():
    """S02-T05: Admin page listing flights that can be cancelled."""
    return render_template("admin_cancel.html", flights=db.get_all_flights())


@bp.route("/admin/cancel/<int:flight_id>", methods=["POST"])
def admin_cancel_flight(flight_id):
    """S02-T05: Cancel a flight and notify every traveler on it."""
    flight = db.get_flight(flight_id)
    if flight is None:
        abort(404)

    db.cancel_flight(flight_id)
    rebooking_link = url_for("main.index", _external=True)
    previews = notifications.preview_cancellation_emails(flight_id, rebooking_link)

    result = None
    if notifications.smtp_configured():
        result = notifications.send_cancellation_notifications(flight_id, rebooking_link)

    return render_template(
        "cancellation_sent.html",
        flight=db.get_flight(flight_id),
        previews=previews,
        result=result,
    )
