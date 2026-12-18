"""Shared helpers: validation, CSRF, decorators, uploads, template filters."""
import os
import re
import secrets
import string
import uuid
from datetime import date, datetime
from functools import wraps

from flask import abort, current_app, flash, redirect, request, session, url_for
from werkzeug.utils import secure_filename

# ---------------------------------------------------------------- validation
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9][0-9\s\-]{8,14}$")


def valid_email(value):
    return bool(value) and len(value) <= 120 and EMAIL_RE.match(value) is not None


def valid_phone(value):
    return bool(value) and PHONE_RE.match(value) is not None


def password_problem(password):
    """Return an error message if the password is weak, otherwise None."""
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain at least one letter and one number."
    return None


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def to_int(value, default=None, minimum=None, maximum=None):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    if minimum is not None and number < minimum:
        return default
    if maximum is not None and number > maximum:
        return default
    return number


def to_decimal(value, default=None):
    try:
        number = round(float(value), 2)
    except (TypeError, ValueError):
        return default
    return number if number >= 0 else default


def generate_booking_reference():
    """Example: TG-20260612-A7K2QX"""
    chars = string.ascii_uppercase + string.digits
    suffix = "".join(secrets.choice(chars) for _ in range(6))
    return f"TG-{date.today():%Y%m%d}-{suffix}"


def safe_next_url(target):
    """Only allow redirects to local paths (prevents open-redirect attacks)."""
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return None


# ---------------------------------------------------------------------- CSRF
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def check_csrf():
    """Called before every POST request."""
    sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
    expected = session.get("_csrf", "")
    if not expected or not secrets.compare_digest(sent, expected):
        abort(400, description="Your session expired or the form was invalid. Please go back and try again.")


# ---------------------------------------------------------------- decorators
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Administrator login required.", "warning")
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)
    return wrapped


# ------------------------------------------------------------------- uploads
def save_image(file_storage, folder):
    """Validate and save an uploaded image. Returns the new file name or None."""
    if not file_storage or not file_storage.filename:
        return None
    name = secure_filename(file_storage.filename)
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        raise ValueError("Image must be a PNG, JPG, WEBP or GIF file.")
    new_name = f"up_{uuid.uuid4().hex[:16]}.{ext}"
    os.makedirs(folder, exist_ok=True)
    file_storage.save(os.path.join(folder, new_name))
    return new_name


def delete_image(folder, filename):
    """Delete a previously uploaded image (never touches external URLs)."""
    if not filename or filename.startswith("http") or "/" in filename or "\\" in filename:
        return
    path = os.path.join(folder, filename)
    if os.path.isfile(path) and filename.startswith("up_"):
        os.remove(path)


# ----------------------------------------------------------- template helpers
def split_lines(text):
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def inr(value):
    try:
        return "₹{:,.0f}".format(float(value))
    except (TypeError, ValueError):
        return "₹0"


def status_class(status):
    return {
        "Pending": "warning",
        "Confirmed": "success",
        "Rejected": "danger",
        "Cancelled": "muted",
        "Cancellation Requested": "info",
        "New": "warning",
        "Read": "info",
        "Replied": "success",
    }.get(status, "muted")


def date_fmt(value, fmt="%d %b %Y"):
    return value.strftime(fmt) if value else ""


def image_url_for(filename, folder="destinations"):
    """Return a URL for a stored image; supports local files and full http(s) URLs."""
    from flask import url_for as _url_for
    if not filename:
        return _url_for("static", filename="images/banners/placeholder.svg")
    if filename.startswith("http"):
        return filename
    return _url_for("static", filename=f"images/{folder}/{filename}")


def package_image(pkg):
    """Package image, falling back to its destination image."""
    if pkg.get("image"):
        return image_url_for(pkg["image"], "packages")
    return image_url_for(pkg.get("destination_image"), "destinations")


# ---------------------------------------------------------------- pagination
def paginate(items, per_page=9):
    """Slice a list for the current ?page=N and return the items plus paging info."""
    total = len(items)
    pages = max(1, -(-total // per_page))
    page = min(to_int(request.args.get("page"), default=1, minimum=1), pages)
    start = (page - 1) * per_page
    return {"items": items[start:start + per_page], "page": page, "pages": pages, "total": total}


def page_url(number):
    """URL of the current page with ?page=number, keeping every other filter."""
    from flask import url_for as _url_for
    args = request.args.to_dict()
    args["page"] = number
    return _url_for(request.endpoint, **(request.view_args or {}), **args)
