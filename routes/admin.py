"""Administrator login, dashboard and management (CRUD) pages."""
import secrets

from flask import (Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for)
from werkzeug.security import check_password_hash


from models import booking as booking_model
from models import contact as contact_model
from models import destination as dest_model
from models import package as pkg_model
from models import review as review_model
from models import user as user_model
from utils import (admin_required, delete_image, paginate, save_image, to_decimal, to_int)

bp = Blueprint("admin", __name__, url_prefix="/admin")


# --------------------------------------------------------------------- auth
def _admin_credentials_ok(email, password):
    cfg = current_app.config
    if not cfg["ADMIN_EMAIL"] or not (cfg["ADMIN_PASSWORD"] or cfg["ADMIN_PASSWORD_HASH"]):
        return False
    email_ok = secrets.compare_digest(email.encode(), cfg["ADMIN_EMAIL"].encode())
    if cfg["ADMIN_PASSWORD_HASH"]:
        pass_ok = check_password_hash(cfg["ADMIN_PASSWORD_HASH"], password)
    else:
        pass_ok = secrets.compare_digest(password.encode(), cfg["ADMIN_PASSWORD"].encode())
    return email_ok and pass_ok


@bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("is_admin"):
        return redirect(url_for("admin.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if _admin_credentials_ok(email, password):
            session.clear()
            session.permanent = True
            session["is_admin"] = True
            flash("Welcome to the TravelGo admin panel.", "success")
            return redirect(url_for("admin.dashboard"))
        flash("Invalid administrator credentials.", "error")
    return render_template("admin/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.pop("is_admin", None)
    flash("Administrator logged out.", "success")
    return redirect(url_for("admin.login"))


# ---------------------------------------------------------------- dashboard
@bp.route("/")
@admin_required
def dashboard():
    counts = booking_model.count_by_status()
    stats = {
        "users": user_model.count_users(),
        "destinations": dest_model.count_destinations(),
        "packages": pkg_model.count_packages(),
        "bookings": counts["Total"],
        "pending": counts.get("Pending", 0),
        "confirmed": counts.get("Confirmed", 0),
        "cancel_requests": counts.get("Cancellation Requested", 0),
        "new_messages": contact_model.count_new(),
    }
    return render_template("admin/dashboard.html", stats=stats,
                           recent_bookings=booking_model.list_all()[:6],
                           recent_messages=contact_model.list_messages()[:5])


# -------------------------------------------------------------------- users
@bp.route("/users")
@admin_required
def users():
    q = request.args.get("q", "").strip()
    pg = paginate(user_model.list_users(q), 15)
    return render_template("admin/users.html", users=pg["items"], pg=pg, q=q)


@bp.route("/users/<int:user_id>")
@admin_required
def user_detail(user_id):
    user = user_model.get_by_id(user_id)
    if not user:
        abort(404)
    return render_template("admin/user_detail.html", user=user, bookings=booking_model.list_for_user(user_id))


@bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def toggle_user(user_id):
    user = user_model.get_by_id(user_id)
    if not user:
        abort(404)
    user_model.set_active(user_id, not user["is_active"])
    flash(f"Account {'activated' if not user['is_active'] else 'deactivated'}.", "success")
    return redirect(request.referrer or url_for("admin.users"))


@bp.route("/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_user(user_id):
    if not user_model.get_by_id(user_id):
        abort(404)
    user_model.delete_user(user_id)  # bookings are kept (user_id becomes NULL)
    flash("User account deleted. Their booking records were kept.", "success")
    return redirect(url_for("admin.users"))


# ------------------------------------------------------------- destinations
def _destination_form():
    f = {k: request.form.get(k, "").strip() for k in
         ("name", "location", "country", "short_description", "description", "attractions",
          "best_time_to_visit", "travel_info")}
    errors = []
    if len(f["name"]) < 2 or len(f["name"]) > 100:
        errors.append("Destination name must be 2-100 characters.")
    if not f["location"] or len(f["location"]) > 150:
        errors.append("Location is required (max 150 characters).")
    if not f["country"] or len(f["country"]) > 80:
        errors.append("Country is required (max 80 characters).")
    if not f["short_description"] or len(f["short_description"]) > 255:
        errors.append("Short description is required (max 255 characters).")
    if len(f["description"]) < 20:
        errors.append("Please write a fuller description (at least 20 characters).")
    return f, errors


@bp.route("/destinations")
@admin_required
def destinations():
    q = request.args.get("q", "").strip()
    pg = paginate(dest_model.list_destinations(search=q), 15)
    return render_template("admin/destinations.html", destinations=pg["items"], pg=pg, q=q)


@bp.route("/destinations/add", methods=["GET", "POST"])
@admin_required
def add_destination():
    form = {}
    if request.method == "POST":
        form, errors = _destination_form()
        image = None
        try:
            image = save_image(request.files.get("image"), current_app.config["UPLOAD_FOLDER_DESTINATIONS"])
        except ValueError as exc:
            errors.append(str(exc))
        if errors:
            for e in errors:
                flash(e, "error")
            delete_image(current_app.config["UPLOAD_FOLDER_DESTINATIONS"], image)
        else:
            form["image"] = image
            dest_model.create_destination(form)
            flash("Destination added.", "success")
            return redirect(url_for("admin.destinations"))
    return render_template("admin/destination_form.html", destination=form, editing=False)


@bp.route("/destinations/<int:dest_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_destination(dest_id):
    destination = dest_model.get_destination(dest_id)
    if not destination:
        abort(404)
    if request.method == "POST":
        form, errors = _destination_form()
        folder = current_app.config["UPLOAD_FOLDER_DESTINATIONS"]
        new_image = None
        try:
            new_image = save_image(request.files.get("image"), folder)
        except ValueError as exc:
            errors.append(str(exc))
        if errors:
            for e in errors:
                flash(e, "error")
            delete_image(folder, new_image)
            form["id"], form["image"] = dest_id, destination["image"]
            destination = form
        else:
            form["image"] = new_image or destination["image"]
            dest_model.update_destination(dest_id, form)
            if new_image:
                delete_image(folder, destination["image"])
            flash("Destination updated.", "success")
            return redirect(url_for("admin.destinations"))
    return render_template("admin/destination_form.html", destination=destination, editing=True)


@bp.route("/destinations/<int:dest_id>/delete", methods=["POST"])
@admin_required
def delete_destination(dest_id):
    destination = dest_model.get_destination(dest_id)
    if not destination:
        abort(404)
    dest_model.delete_destination(dest_id)  # its packages are deleted too (ON DELETE CASCADE)
    delete_image(current_app.config["UPLOAD_FOLDER_DESTINATIONS"], destination["image"])
    flash("Destination and its packages deleted.", "success")
    return redirect(url_for("admin.destinations"))


# ----------------------------------------------------------------- packages
def _package_form():
    f = {k: request.form.get(k, "").strip() for k in
         ("package_name", "category", "description", "inclusions", "exclusions", "itinerary",
          "accommodation", "transportation")}
    f["destination_id"] = to_int(request.form.get("destination_id"), minimum=1)
    f["duration"] = to_int(request.form.get("duration"), minimum=1, maximum=60)
    f["price"] = to_decimal(request.form.get("price"))
    errors = []
    if not f["destination_id"] or not dest_model.get_destination(f["destination_id"]):
        errors.append("Please choose a valid destination.")
    if len(f["package_name"]) < 3 or len(f["package_name"]) > 150:
        errors.append("Package name must be 3-150 characters.")
    if not f["category"] or len(f["category"]) > 50:
        errors.append("Category is required (e.g. Honeymoon, Family, Adventure).")
    if len(f["description"]) < 20:
        errors.append("Please write a fuller description (at least 20 characters).")
    if f["duration"] is None:
        errors.append("Duration must be between 1 and 60 days.")
    if f["price"] is None or f["price"] <= 0:
        errors.append("Price per person must be a positive number.")
    f["accommodation"] = f["accommodation"] or None
    f["transportation"] = f["transportation"] or None
    return f, errors


@bp.route("/packages")
@admin_required
def packages():
    q = request.args.get("q", "").strip()
    pg = paginate(pkg_model.list_packages(search=q), 15)
    return render_template("admin/packages.html", packages=pg["items"], pg=pg, q=q)


@bp.route("/packages/add", methods=["GET", "POST"])
@admin_required
def add_package():
    form = {"destination_id": to_int(request.args.get("destination"))}
    if request.method == "POST":
        form, errors = _package_form()
        image = None
        try:
            image = save_image(request.files.get("image"), current_app.config["UPLOAD_FOLDER_PACKAGES"])
        except ValueError as exc:
            errors.append(str(exc))
        if errors:
            for e in errors:
                flash(e, "error")
            delete_image(current_app.config["UPLOAD_FOLDER_PACKAGES"], image)
        else:
            form["image"] = image
            pkg_model.create_package(form)
            flash("Package added.", "success")
            return redirect(url_for("admin.packages"))
    return render_template("admin/package_form.html", package=form, editing=False,
                           destinations=dest_model.list_destinations())


@bp.route("/packages/<int:package_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_package(package_id):
    package = pkg_model.get_package(package_id)
    if not package:
        abort(404)
    if request.method == "POST":
        form, errors = _package_form()
        folder = current_app.config["UPLOAD_FOLDER_PACKAGES"]
        new_image = None
        try:
            new_image = save_image(request.files.get("image"), folder)
        except ValueError as exc:
            errors.append(str(exc))
        if errors:
            for e in errors:
                flash(e, "error")
            delete_image(folder, new_image)
            form["id"], form["image"] = package_id, package["image"]
            package = form
        else:
            form["image"] = new_image or package["image"]
            pkg_model.update_package(package_id, form)
            if new_image:
                delete_image(folder, package["image"])
            flash("Package updated.", "success")
            return redirect(url_for("admin.packages"))
    return render_template("admin/package_form.html", package=package, editing=True,
                           destinations=dest_model.list_destinations())


@bp.route("/packages/<int:package_id>/delete", methods=["POST"])
@admin_required
def delete_package(package_id):
    package = pkg_model.get_package(package_id)
    if not package:
        abort(404)
    pkg_model.delete_package(package_id)  # past bookings keep their package name snapshot
    delete_image(current_app.config["UPLOAD_FOLDER_PACKAGES"], package["image"])
    flash("Package deleted.", "success")
    return redirect(url_for("admin.packages"))


# ----------------------------------------------------------------- bookings
@bp.route("/bookings")
@admin_required
def bookings():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    pg = paginate(booking_model.list_all(q, status), 15)
    return render_template("admin/bookings.html", bookings=pg["items"], pg=pg, q=q, status=status,
                           statuses=current_app.config["BOOKING_STATUSES"])


@bp.route("/bookings/<int:booking_id>")
@admin_required
def booking_detail(booking_id):
    booking = booking_model.get_by_id(booking_id)
    if not booking:
        abort(404)
    return render_template("admin/booking_detail.html", booking=booking,
                           statuses=current_app.config["BOOKING_STATUSES"])


@bp.route("/bookings/<int:booking_id>/status", methods=["POST"])
@admin_required
def update_booking_status(booking_id):
    booking = booking_model.get_by_id(booking_id)
    status = request.form.get("status", "")
    if not booking:
        abort(404)
    if status not in current_app.config["BOOKING_STATUSES"]:
        flash("Invalid booking status.", "error")
    else:
        booking_model.update_status(booking_id, status)
        flash(f"Booking {booking['booking_reference']} marked as {status}.", "success")
    return redirect(request.form.get("back") if (request.form.get("back") or "").startswith("/admin") else url_for("admin.bookings"))


# ----------------------------------------------------------------- messages
@bp.route("/messages")
@admin_required
def messages():
    status = request.args.get("status", "")
    q = request.args.get("q", "").strip()
    pg = paginate(contact_model.list_messages(status, q), 15)
    return render_template("admin/messages.html", messages=pg["items"], pg=pg,
                           status=status, q=q, statuses=current_app.config["MESSAGE_STATUSES"])


@bp.route("/messages/<int:message_id>/status", methods=["POST"])
@admin_required
def update_message_status(message_id):
    status = request.form.get("status", "")
    if not contact_model.get_message(message_id):
        abort(404)
    if status in current_app.config["MESSAGE_STATUSES"]:
        contact_model.set_status(message_id, status)
        flash("Message status updated.", "success")
    return redirect(url_for("admin.messages", status=request.form.get("filter", "")))


@bp.route("/messages/<int:message_id>/delete", methods=["POST"])
@admin_required
def delete_message(message_id):
    if not contact_model.get_message(message_id):
        abort(404)
    contact_model.delete_message(message_id)
    flash("Message deleted.", "success")
    return redirect(url_for("admin.messages"))


# ------------------------------------------------------------------ reviews
@bp.route("/reviews")
@admin_required
def reviews():
    pg = paginate(review_model.list_all(), 15)
    return render_template("admin/reviews.html", reviews=pg["items"], pg=pg)


@bp.route("/reviews/<int:review_id>/delete", methods=["POST"])
@admin_required
def delete_review(review_id):
    if not review_model.get_review(review_id):
        abort(404)
    review_model.delete_review(review_id)
    flash("Review deleted.", "success")
    return redirect(url_for("admin.reviews"))
