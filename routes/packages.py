"""Package listing and detail pages."""
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from models import destination as dest_model
from models import package as pkg_model
from models import review as review_model
from utils import login_required, paginate, to_int

bp = Blueprint("packages", __name__)


@bp.route("/packages")
def package_list():
    q = request.args.get("q", "").strip()
    destination_id = to_int(request.args.get("destination"), minimum=1)
    budget = request.args.get("budget", "")
    duration = request.args.get("duration", "")
    category = request.args.get("category", "")
    pg = paginate(pkg_model.list_packages(q, destination_id, budget, duration, category), 9)
    return render_template(
        "packages.html",
        packages=pg["items"],
        pg=pg,
        destinations=dest_model.list_destinations(),
        categories=pkg_model.list_categories(),
        f={"q": q, "destination": destination_id, "budget": budget, "duration": duration, "category": category},
    )


@bp.route("/packages/<int:package_id>")
def package_detail(package_id):
    package = pkg_model.get_package(package_id)
    if not package:
        abort(404)
    user_id = session.get("user_id")
    return render_template(
        "package_details.html",
        package=package,
        reviews=review_model.list_for_package(package_id),
        can_review=bool(user_id) and review_model.can_review(package_id, user_id),
        my_review=review_model.get_user_review(package_id, user_id) if user_id else None,
    )


@bp.route("/packages/<int:package_id>/review", methods=["POST"])
@login_required
def submit_review(package_id):
    package = pkg_model.get_package(package_id)
    if not package:
        abort(404)
    user_id = session["user_id"]
    rating = to_int(request.form.get("rating"), minimum=1, maximum=5)
    comment = request.form.get("comment", "").strip()
    if not review_model.can_review(package_id, user_id):
        flash("Only travellers with a confirmed booking for this package can review it.", "error")
    elif rating is None:
        flash("Please choose a rating from 1 to 5.", "error")
    elif len(comment) > 1000:
        flash("Review must be under 1000 characters.", "error")
    else:
        review_model.save_review(package_id, user_id, session.get("user_name", "Traveller"), rating, comment or None)
        flash("Thank you! Your review has been saved.", "success")
    return redirect(url_for("packages.package_detail", package_id=package_id) + "#reviews")
