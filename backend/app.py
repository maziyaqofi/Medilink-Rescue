
from pathlib import Path

from flask import Flask, app, render_template
from sqlalchemy import text

from backend.config import Config
from backend.extensions import db
from backend.models import Patient
from backend.routes.patient_routes import patient_bp

from backend.routes.auth_routes import auth_bp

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

    # Inisialisasi database
    db.init_app(app)

    # Registrasi API pasien
    app.register_blueprint(patient_bp)
    app.register_blueprint(auth_bp)

    # Membuat tabel database
    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/test-db")
    def test_db():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return {
                "database": "PostgreSQL",
                "status": "Connection successful"
            }

        except Exception as error:
            return {
                "database": "PostgreSQL",
                "status": "Connection failed",
                "error": str(error)
            }, 500

    return app


if __name__ == "__main__":
    app = create_app()

    app.run(debug=True, port=5001)
