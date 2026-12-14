import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    # Par défaut SQLite pour dev rapide si DATABASE_URL non défini
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///dev.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    if os.environ.get("FLASK_ENV") == "production" or os.environ.get("RENDER"):
        SESSION_COOKIE_SECURE = True
        REMEMBER_COOKIE_SECURE = True

    @staticmethod
    def normalize_database_url(url: str | None) -> str | None:
        return url
