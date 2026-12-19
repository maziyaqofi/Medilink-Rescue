import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Flask security
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Session cookie
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    # Session expiration
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    # CSRF Protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    WTF_CSRF_HEADERS = ["X-CSRFToken", "X-CSRF-Token"]

    EMERGENCY_BASE_URL = os.getenv(
        "EMERGENCY_BASE_URL",
        "http://127.0.0.1:5001/emergency"
    )
