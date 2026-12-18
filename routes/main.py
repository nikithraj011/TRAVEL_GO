"""Home, About and global search."""
from flask import Blueprint, redirect, render_template, request, url_for

from models import destination as dest_model
from models import package as pkg_model

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template(
        "index.html",
        destinations=dest_model.list_destinations(limit=6),
        packages=pkg_model.list_packages(limit=6),
        all_destinations=dest_model.list_destinations(),
        stats={"destinations": dest_model.count_destinations(), "packages": pkg_model.count_packages()},
    )


@bp.route("/search")
def search():
    """Hero search box: send the visitor to the destinations or packages page with the query."""
    q = request.args.get("q", "").strip()
    kind = request.args.get("type", "destinations")
    if kind == "packages":
        return redirect(url_for("packages.package_list", q=q))
    return redirect(url_for("destinations.destination_list", q=q))


@bp.route("/about")
def about():
    return render_template("about.html")
