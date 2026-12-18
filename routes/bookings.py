"""Booking workflow and the logged-in user's dashboard, profile and bookings."""
from datetime import date

from flask import (Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from models import booking as booking_model
from models import destination as dest_model
from models import package as pkg_model
from models import user as user_model
from utils import (generate_booking_reference, login_required, parse_date, password_problem, to_int,
                   valid_email, valid_phone)

bp = Blueprint("bookings", __name__)


def _package_options():
    """Package data handed to booking.js (dependent dropdowns + live price)."""
    return [
        {"id": p["id"], "destination_id": p["destination_id"], "name": p["package_name"],
         "price": float(p["price"]), "duration": p["duration"]}
        for p in pkg_model.list_packages()
    ]


def _is_upcoming(b):
    return b["booking_status"] in ("Pending", "Confirmed") and b["travel_date"] >= date.today()


# ------------------------------------------------------------------ booking
@bp.route("/book", methods=["GET", "POST"])
@login_required
def book():
    user = user_model.get_by_id(session["user_id"])
    if not user:  # account was deleted while logged in
        session.clear()
        return redirect(url_for("auth.login"))

    selected_id = to_int(request.values.get("package"), minimum=1)
    form = {
        "customer_name": user["full_name"], "email": user["email"], "phone": user["phone"],
        "package_id": selected_id, "travelers": 1, "travel_date": "", "special_requests": "",
    }

    if request.method == "POST":
        form.update({
            "customer_name": request.form.get("customer_name", "").strip(),
            "email": request.form.get("email", "").strip().lower(),
            "phone": request.form.get("phone", "").strip(),
            "package_id": to_int(request.form.get("package_id"), minimum=1),
            "travelers": request.form.get("travelers", "").strip(),
            "travel_date": request.form.get("travel_date", "").strip(),
            "special_requests": request.form.get("special_requests", "").strip(),
        })
        errors = []
        package = pkg_model.get_package(form["package_id"]) if form["package_id"] else None
        travelers = to_int(form["travelers"], minimum=1, maximum=current_app.config["MAX_TRAVELERS"])
        travel_date = parse_date(form["travel_date"])
        posted_destination = to_int(request.form.get("destination_id"))

        if len(form["customer_name"]) < 2 or len(form["customer_name"]) > 100:
            errors.append("Customer name must be 2-100 characters.")
        if not valid_email(form["email"]):
            errors.append("Please enter a valid email address.")
        if not valid_phone(form["phone"]):
            errors.append("Please enter a valid phone number.")
        if not package:
            errors.append("Please select a valid travel package.")
        elif posted_destination and posted_destination != package["destination_id"]:
            errors.append("The selected package does not belong to the selected destination.")
        if travelers is None:
            errors.append(f"Number of travelers must be between 1 and {current_app.config['MAX_TRAVELERS']}.")
        if travel_date is None:
            errors.append("Please choose a valid travel date.")
        elif travel_date <= date.today():
            errors.append("Travel date must be in the future.")
        if len(form["special_requests"]) > 1000:
            errors.append("Special requests must be under 1000 characters.")

        if not errors:
            reference = generate_booking_reference()
            while booking_model.reference_exists(reference):
                reference = generate_booking_reference()
            # The total is always calculated on the server, never trusted from the browser.
            booking_model.create_booking({
                "reference": reference, "user_id": user["id"], "package_id": package["id"],
                "package_name": package["package_name"], "destination_name": package["destination_name"],
                "customer_name": form["customer_name"], "email": form["email"], "phone": form["phone"],
                "travelers": travelers, "travel_date": travel_date,
                "total_price": round(float(package["price"]) * travelers, 2),
                "special_requests": form["special_requests"] or None,
            })
            flash("Reservation request submitted successfully!", "success")
            return redirect(url_for("bookings.confirmation", reference=reference))
        for e in errors:
            flash(e, "error")

    return render_template(
        "booking.html",
        form=form,
        destinations=dest_model.list_destinations(),
        package_options=_package_options(),
        max_travelers=current_app.config["MAX_TRAVELERS"],
        min_date=date.fromordinal(date.today().toordinal() + 1).isoformat(),
    )


@bp.route("/booking/confirmation/<reference>")
@login_required
def confirmation(reference):
    booking = booking_model.get_by_reference(reference, session["user_id"])
    if not booking:
        abort(404)
    return render_template("booking_confirmation.html", booking=booking)


# ---------------------------------------------------------------- dashboard
@bp.route("/dashboard")
@login_required
def dashboard():
    user = user_model.get_by_id(session["user_id"])
    if not user:
        session.clear()
        return redirect(url_for("auth.login"))
    bookings = booking_model.list_for_user(user["id"])
    upcoming = sorted([b for b in bookings if _is_upcoming(b)], key=lambda b: b["travel_date"])
    previous = [b for b in bookings if not _is_upcoming(b)]
    return render_template("user/dashboard.html", user=user, bookings=bookings, upcoming=upcoming,
                           previous=previous)


@bp.route("/my-bookings")
@login_required
def my_bookings():
    return render_template("user/my_bookings.html", bookings=booking_model.list_for_user(session["user_id"]),
                           today=date.today())


@bp.route("/my-bookings/<reference>")
@login_required
def booking_detail(reference):
    booking = booking_model.get_by_reference(reference, session["user_id"])
    if not booking:
        abort(404)
    can_cancel = booking["booking_status"] in ("Pending", "Confirmed") and booking["travel_date"] > date.today()
    return render_template("user/booking_detail.html", booking=booking, can_cancel=can_cancel)


@bp.route("/my-bookings/<reference>/cancel", methods=["POST"])
@login_required
def cancel_booking(reference):
    booking = booking_model.get_by_reference(reference, session["user_id"])
    if not booking:
        abort(404)
    if booking["booking_status"] not in ("Pending", "Confirmed") or booking["travel_date"] <= date.today():
        flash("This booking can no longer be cancelled online. Please contact support.", "error")
    elif booking["booking_status"] == "Pending":
        booking_model.update_status_for_user(booking["id"], session["user_id"], "Cancelled")
        flash("Your reservation request has been cancelled.", "success")
    else:  # confirmed bookings need admin approval
        booking_model.update_status_for_user(booking["id"], session["user_id"], "Cancellation Requested")
        flash("Cancellation requested. Our team will review it and update your booking status.", "success")
    return redirect(url_for("bookings.booking_detail", reference=reference))


# ------------------------------------------------------------------ profile
@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = user_model.get_by_id(session["user_id"])
    if not user:
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        action = request.form.get("action")
        if action == "profile":
            name = request.form.get("full_name", "").strip()
            phone = request.form.get("phone", "").strip()
            if len(name) < 2 or len(name) > 100:
                flash("Full name must be 2-100 characters.", "error")
            elif not valid_phone(phone):
                flash("Please enter a valid phone number.", "error")
            else:
                user_model.update_profile(user["id"], name, phone)
                session["user_name"] = name
                flash("Profile updated successfully.", "success")
                return redirect(url_for("bookings.profile"))
        elif action == "password":
            current = request.form.get("current_password", "")
            new = request.form.get("new_password", "")
            confirm = request.form.get("confirm_password", "")
            problem = password_problem(new)
            if not check_password_hash(user["password"], current):
                flash("Current password is incorrect.", "error")
            elif problem:
                flash(problem, "error")
            elif new != confirm:
                flash("New password and confirmation do not match.", "error")
            else:
                user_model.update_password(user["id"], generate_password_hash(new))
                flash("Password changed successfully.", "success")
                return redirect(url_for("bookings.profile"))
    return render_template("user/profile.html", user=user)
