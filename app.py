"""TravelGo - Flask application entry point.

Run with:  python app.py
"""
import os
from datetime import date

from flask import Flask, render_template, request, session

import database
import utils
from config import Config


def create_app():
    Config.validate()
    app = Flask(__name__)
    app.config.from_object(Config)

    database.init_app(app)

    # ---- blueprints (each file in /routes handles one area of the site)
    from routes.main import bp as main_bp
    from routes.auth import bp as auth_bp
    from routes.destinations import bp as destinations_bp
    from routes.packages import bp as packages_bp
    from routes.bookings import bp as bookings_bp
    from routes.contact import bp as contact_bp
    from routes.admin import bp as admin_bp

    for blueprint in (main_bp, auth_bp, destinations_bp, packages_bp, bookings_bp, contact_bp, admin_bp):
        app.register_blueprint(blueprint)

    # ---- template helpers
    app.jinja_env.filters.update(
        inr=utils.inr, lines=utils.split_lines, date_fmt=utils.date_fmt, status_class=utils.status_class
    )
    app.jinja_env.globals.update(
        csrf_token=utils.csrf_token, img=utils.image_url_for, package_img=utils.package_image, page_url=utils.page_url
    )

    @app.context_processor
    def inject_user():
        return {
            "current_user_name": session.get("user_name"),
            "is_logged_in": bool(session.get("user_id")),
            "is_admin": bool(session.get("is_admin")),
            "now_year": date.today().year,
        }

    # ---- security: CSRF check for every POST + basic security headers
    @app.before_request
    def csrf_protect():
        if request.method == "POST":
            utils.check_csrf()

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    # ---- error pages
    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, title="Request not accepted",
                               message=getattr(error, "description", "Bad request.")), 400

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, title="Page not found",
                               message="The page you are looking for does not exist or has moved."), 404

    @app.errorhandler(413)
    def too_large(error):
        return render_template("error.html", code=413, title="File too large",
                               message="The uploaded file is larger than 4 MB."), 413

    @app.errorhandler(500)
    def server_error(error):
        return render_template("error.html", code=500, title="Something went wrong",
                               message="We hit an unexpected problem. Please try again in a moment."), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", host="127.0.0.1", port=5000)
