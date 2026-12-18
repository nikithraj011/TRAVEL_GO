"""User registration, login and logout."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import mysql.connector

from models import user as user_model
from utils import password_problem, safe_next_url, valid_email, valid_phone

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("bookings.dashboard"))
    form = {}
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("full_name", "email", "phone")}
        form["email"] = form["email"].lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        errors = []

        if len(form["full_name"]) < 2 or len(form["full_name"]) > 100:
            errors.append("Full name must be between 2 and 100 characters.")
        if not valid_email(form["email"]):
            errors.append("Please enter a valid email address.")
        if not valid_phone(form["phone"]):
            errors.append("Please enter a valid phone number (9-15 digits, optional + prefix).")
        problem = password_problem(password)
        if problem:
            errors.append(problem)
        if password != confirm:
            errors.append("Password and confirm password do not match.")
        if not errors and user_model.get_by_email(form["email"]):
            errors.append("This email is already registered. Please log in instead.")

        if not errors:
            try:
                user_model.create_user(form["full_name"], form["email"], form["phone"],
                                       generate_password_hash(password))
            except mysql.connector.IntegrityError:  # two people registering the same email at once
                errors.append("This email is already registered. Please log in instead.")
            else:
                flash("Account created successfully! Please log in.", "success")
                return redirect(url_for("auth.login"))
        for e in errors:
            flash(e, "error")
    return render_template("register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("bookings.dashboard"))
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = user_model.get_by_email(email) if valid_email(email) else None

        if not email or not password:
            flash("Please enter both email and password.", "error")
        elif not user or not check_password_hash(user["password"], password):
            flash("Incorrect email or password.", "error")
        elif not user["is_active"]:
            flash("Your account has been deactivated. Please contact support.", "error")
        else:
            session.clear()  # prevents session fixation
            session.permanent = True
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            flash(f"Welcome back, {user['full_name'].split()[0]}!", "success")
            return redirect(safe_next_url(request.args.get("next")) or url_for("bookings.dashboard"))
    return render_template("login.html", email=email)


@bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("main.index"))
