"""Contact form."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import contact as contact_model
from utils import valid_email

bp = Blueprint("contact", __name__)


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    form = {}
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("name", "email", "subject", "message")}
        errors = []
        if len(form["name"]) < 2 or len(form["name"]) > 100:
            errors.append("Please enter your name (2-100 characters).")
        if not valid_email(form["email"]):
            errors.append("Please enter a valid email address.")
        if len(form["subject"]) < 3 or len(form["subject"]) > 150:
            errors.append("Subject must be 3-150 characters.")
        if len(form["message"]) < 10 or len(form["message"]) > 2000:
            errors.append("Message must be 10-2000 characters.")
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            contact_model.create_message(form["name"], form["email"].lower(), form["subject"], form["message"])
            flash("Thank you! Your message has been sent. We will reply within 24 hours.", "success")
            return redirect(url_for("contact.contact"))
    return render_template("contact.html", form=form)
