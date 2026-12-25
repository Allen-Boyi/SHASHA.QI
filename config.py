# config.py — clean, no app reference
import json
import os
from dotenv import load_dotenv

load_dotenv()


def _normalize_db_url(raw_url: str | None) -> str | None:
    if not raw_url:
        return None
    if raw_url.startswith("mysql://"):
        return raw_url.replace("mysql://", "mysql+pymysql://", 1)
    return raw_url


def _build_engine_options() -> dict:
    ca_path = "/etc/secrets/isrgrootx1.pem"
    connect_args: dict = {}
    if os.path.exists(ca_path):
        connect_args["ssl"] = {"ca": ca_path}

    return {
        "connect_args": connect_args,
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }


def _load_google_info() -> dict | None:
    raw = os.getenv("GOOGLE_CREDINTIALS") or os.getenv("GOOGLE_CREDENTIALS")
    if not raw:
        return None
    return json.loads(raw)


class Config:
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(os.getenv("DATABASE_URL"))
    SQLALCHEMY_ENGINE_OPTIONS = _build_engine_options()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    EMAIL_HOST = os.getenv("EMAIL_HOST")
    EMAIL_PORT = int(os.getenv("EMAIL_PORT", 587))
    EMAIL_USER = os.getenv("EMAIL_USER")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
    APP_NAME = os.getenv("APP_NAME")
    WEBSITE_URL = os.getenv("WEBSITE_URL", "https://shasha-qi-1.onrender.com")
    ORG_PHONE_NUMBER = os.getenv("ORG_PHONE_NUMBER")

    CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME")
    CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY")
    CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET")

    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    GDRIVE_ROOT_FOLDER_ID = os.getenv("GDRIVE_ROOT_FOLDER_ID")
    GOOGLE_INFO = _load_google_info()
    GOOGLE_TOKEN_JSON = os.getenv("GOOGLE_TOKEN_JSON")

    # Match cross-site HTTPS cookie requirements used in app.py
    SESSION_COOKIE_SAMESITE = "None"
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = 24 * 60 * 60  # 24 hours in seconds

    HASHIDS_SALT = os.getenv("HASHIDS_SALT", "default-fallback-salt-change-me")
