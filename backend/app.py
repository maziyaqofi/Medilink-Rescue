from flask import Flask
from sqlalchemy import text

from backend.config import Config
from backend.extensions import db
from backend.models import Patient
from backend.routes.patient_routes import patient_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    # Inisialisasi database
    db.init_app(app)

    app.register_blueprint(patient_bp)

    # Membuat tabel database
    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return {
            "application": "Medilink Rescue",
            "status": "Backend is running"
        }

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
    app.run(debug=True)