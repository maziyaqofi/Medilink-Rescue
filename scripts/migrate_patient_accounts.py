from sqlalchemy import text

from backend.app import create_app
from backend.extensions import db
from backend.models import Patient, PatientProfile

app = create_app()

def migrate():
    with app.app_context():
        print("Starting Medilink Rescue database migration...")

        # Pastikan koneksi database tersedia.
        with db.engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("Database connection successful.")

        # Hapus hanya tabel lama yang telah disepakati.
        # Tabel lain tidak disentuh.
        with db.engine.begin() as connection:
            connection.execute(
                text("DROP TABLE IF EXISTS staff CASCADE")
            )
            connection.execute(
                text("DROP TABLE IF EXISTS patients CASCADE")
            )

        print("Legacy tables removed.")

        # Membuat tabel baru berdasarkan model terbaru.
        db.create_all()

        print("New tables created.")

        # Verifikasi tabel.
        with db.engine.connect() as connection:
            result = connection.execute(text("""
                SELECT tablename
                FROM pg_tables
                WHERE schemaname = 'public'
                ORDER BY tablename
            """))

            tables = [row[0] for row in result]

        print("\nCurrent database tables:")
        for table in tables:
            print(f"- {table}")

        expected = {"patients", "patient_profiles"}

        if not expected.issubset(set(tables)):
            raise RuntimeError(
                "Migration verification failed."
            )

        if "staff" in tables:
            raise RuntimeError(
                "Legacy staff table still exists."
            )

        print("\nMigration completed successfully.")


if __name__ == "__main__":
    migrate()
