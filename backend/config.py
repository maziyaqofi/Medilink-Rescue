
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Flask Session
    SECRET_KEY = os.getenv("SECRET_KEY")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # False untuk pengembangan lokal menggunakan HTTP.
    # Aktifkan True ketika aplikasi sudah menggunakan HTTPS.
    SESSION_COOKIE_SECURE = False
