from pathlib import Path

from flask import Flask, render_template
from sqlalchemy import text
from flask_wtf.csrf import generate_csrf, CSRFError

from backend.config import Config
from backend.extensions import db, csrf, limiter, migrate
from backend.routes.patient_auth_routes import patient_auth_bp
from backend.routes.patient_profile_routes import patient_profile_bp
from backend.routes.patient_qr_routes import patient_qr_bp

from backend.routes.patient_medical_information_routes import (
    patient_medical_information_bp
)


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


def create_app():
    app = Flask(
        __name__,
        template_folder=str(FRONTEND_DIR),
        static_folder=str(FRONTEND_DIR),
        static_url_path=""
    )

    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    limiter.init_app(app)

    # CSRF error handler
    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return {
            "success": False,
            "error": "CSRF validation failed",
            "message": error.description
        }, 400

    # Register API blueprints
    app.register_blueprint(patient_auth_bp)
    app.register_blueprint(patient_profile_bp)
    app.register_blueprint(patient_qr_bp)
    app.register_blueprint(patient_medical_information_bp)

    # Public authentication pages
    @app.route("/")
    @app.route("/login")
    @app.route("/register")
    def authentication_pages():
        return render_template("index.html")

    # Patient portal pages
    @app.route("/dashboard")
    @app.route("/personal-information")
    @app.route("/medical-information")
    @app.route("/emergency-contacts")
    @app.route("/privacy-consent")
    @app.route("/my-qr")
    @app.route("/account-settings")
    def patient_pages():
        return render_template("index.html")

    # Database connection test
    @app.route("/test-db")
    def test_db():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return {
                "database": "PostgreSQL",
                "status": "Connection successful"
            }

        except Exception:
            app.logger.exception("Database connection failed")

            return {
                "database": "PostgreSQL",
                "status": "Connection failed"
            }, 500

    # CSRF token endpoint
    @app.route("/api/csrf-token", methods=["GET"])
    def get_csrf_token():
        return {
            "csrf_token": generate_csrf()
        }, 200, {
            "Cache-Control": "no-store"
        }

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5001)
