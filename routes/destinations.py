"""Destination listing and detail pages."""
from flask import Blueprint, abort, render_template, request

from utils import paginate

from models import destination as dest_model
from models import package as pkg_model

bp = Blueprint("destinations", __name__)


@bp.route("/destinations")
def destination_list():
    q = request.args.get("q", "").strip()
    country = request.args.get("country", "").strip()
    pg = paginate(dest_model.list_destinations(search=q, country=country), 9)
    return render_template(
        "destinations.html",
        destinations=pg["items"],
        pg=pg,
        countries=dest_model.list_countries(),
        q=q,
        country=country,
    )


@bp.route("/destinations/<int:dest_id>")
def destination_detail(dest_id):
    destination = dest_model.get_destination(dest_id)
    if not destination:
        abort(404)
    return render_template(
        "destination_details.html",
        destination=destination,
        packages=pkg_model.packages_for_destination(dest_id),
    )
