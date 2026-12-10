
from getpass import getpass

from backend.app import create_app
from backend.extensions import db
from backend.models import Staff

# Membuat konteks aplikasi Flask
app = create_app()

with app.app_context():
    # Mencari akun Medical Staff
    staff = Staff.query.filter_by(username="admin_staff").first()

    if not staff:
        print("Staff account not found.")
        raise SystemExit(1)

    # Meminta password baru tanpa menampilkannya di terminal
    password = getpass("New password: ")
    confirm_password = getpass("Confirm new password: ")

    # Validasi password
    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        raise SystemExit(1)

    if password != confirm_password:
        print("Passwords do not match.")
        raise SystemExit(1)

    # Hash password baru menggunakan Argon2id
    staff.set_password(password)

    # Menyimpan perubahan ke database
    db.session.commit()

    print("Password updated successfully.")
