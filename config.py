"""Application configuration. All secrets are read from environment variables (.env)."""
import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    # Flask / session security
    SECRET_KEY = os.getenv("SECRET_KEY")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"  # set 1 behind HTTPS
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    # MySQL
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "travelgo_db")

    # Admin credentials (never hard-coded in templates or JavaScript)
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip().lower()
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
    ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "")  # optional, preferred in production

    # File uploads (admin image upload)
    UPLOAD_FOLDER_DESTINATIONS = os.path.join(BASE_DIR, "static", "images", "destinations")
    UPLOAD_FOLDER_PACKAGES = os.path.join(BASE_DIR, "static", "images", "packages")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
    MAX_CONTENT_LENGTH = 4 * 1024 * 1024  # 4 MB per request

    # Business rules
    MAX_TRAVELERS = 20
    BOOKING_STATUSES = ["Pending", "Confirmed", "Rejected", "Cancelled", "Cancellation Requested"]
    MESSAGE_STATUSES = ["New", "Read", "Replied"]

    @classmethod
    def validate(cls):
        if not cls.SECRET_KEY or cls.SECRET_KEY.startswith("change-me"):
            raise RuntimeError(
                "SECRET_KEY is missing. Copy .env.example to .env and set a long random SECRET_KEY."
            )
