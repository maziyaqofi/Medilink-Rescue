
from getpass import getpass

from backend.app import create_app
from backend.extensions import db
from backend.models import Staff


app = create_app()

with app.app_context():
    print("=== Create Medical Staff Account ===")

    username = input("Username: ").strip()

    if not username:
        print("Username cannot be empty.")
        raise SystemExit(1)

    if Staff.query.filter_by(username=username).first():
        print("Username already exists.")
        raise SystemExit(1)

    password = getpass("Password: ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        raise SystemExit(1)

    if password != confirm_password:
        print("Passwords do not match.")
        raise SystemExit(1)

    staff = Staff(username=username)
    staff.set_password(password)

    db.session.add(staff)
    db.session.commit()

    print(f"Medical Staff account '{username}' created successfully.")
