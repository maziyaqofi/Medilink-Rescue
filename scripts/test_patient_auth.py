from uuid import uuid4

from backend.app import create_app
from backend.extensions import db
from backend.models import Patient

app = create_app()
app.config["TESTING"] = True

suffix = uuid4().hex[:8]

email_1 = f"patient1_{suffix}@example.test"
email_2 = f"patient2_{suffix}@example.test"

username_1 = f"patient1_{suffix}"
username_2 = f"patient2_{suffix}"

password_1 = "TestPassword123!"
password_2 = "AnotherPassword456!"

results = []


def check(name, condition):
    status = "PASS" if condition else "FAIL"
    results.append((name, status))
    print(f"[{status}] {name}")


try:
    with app.app_context():

        # Dua client mewakili dua pasien berbeda.
        client_1 = app.test_client()
        client_2 = app.test_client()

        # 1. Register pasien pertama.
        response = client_1.post(
            "/api/patient-auth/register",
            json={
                "email": email_1,
                "username": username_1,
                "password": password_1
            }
        )

        check("Register patient 1", response.status_code == 201)

        # 2. Register pasien kedua.
        response = client_2.post(
            "/api/patient-auth/register",
            json={
                "email": email_2,
                "username": username_2,
                "password": password_2
            }
        )

        check("Register patient 2", response.status_code == 201)

        # 3. Email yang sama tidak boleh digunakan lagi.
        response = client_1.post(
            "/api/patient-auth/register",
            json={
                "email": email_1,
                "username": f"duplicate_{suffix}",
                "password": password_1
            }
        )

        check("Duplicate email rejected", response.status_code == 409)

        # 4. Password harus tersimpan sebagai Argon2id.
        patient_1 = Patient.query.filter_by(email=email_1).first()

        check(
            "Password stored as Argon2id",
            patient_1.password_hash.startswith("$argon2id$")
        )

        check(
            "Plaintext password not stored",
            patient_1.password_hash != password_1
        )

        # 5. Login menggunakan email.
        response = client_1.post(
            "/api/patient-auth/login",
            json={
                "identifier": email_1,
                "password": password_1
            }
        )

        check("Login using email", response.status_code == 200)

        # 6. Periksa identitas pasien yang login.
        response = client_1.get("/api/patient-auth/me")
        data = response.get_json()

        check(
            "Patient 1 session identity",
            response.status_code == 200
            and data["patient"]["email"] == email_1
        )

        # 7. Pasien kedua belum login.
        response = client_2.get("/api/patient-auth/me")

        check(
            "Patient 2 cannot access without login",
            response.status_code == 401
        )

        # 8. Login pasien kedua menggunakan username.
        response = client_2.post(
            "/api/patient-auth/login",
            json={
                "identifier": username_2,
                "password": password_2
            }
        )

        check("Login using username", response.status_code == 200)

        # 9. Pastikan identitas kedua akun tidak tertukar.
        response_1 = client_1.get("/api/patient-auth/me")
        response_2 = client_2.get("/api/patient-auth/me")

        data_1 = response_1.get_json()
        data_2 = response_2.get_json()

        check(
            "Patient sessions are isolated",
            data_1["patient"]["email"] == email_1
            and data_2["patient"]["email"] == email_2
        )

        # 10. Logout pasien pertama.
        response = client_1.post("/api/patient-auth/logout")

        check("Logout patient 1", response.status_code == 200)

        response = client_1.get("/api/patient-auth/me")

        check(
            "Patient 1 session ended",
            response.status_code == 401
        )

        # 11. Pasien kedua tetap login.
        response = client_2.get("/api/patient-auth/me")

        check(
            "Patient 2 session remains active",
            response.status_code == 200
        )

finally:
    # Hapus hanya dua akun dummy yang dibuat oleh script ini.
    with app.app_context():
        Patient.query.filter(
            Patient.email.in_([email_1, email_2])
        ).delete(synchronize_session=False)

        db.session.commit()

    print("\nTemporary test accounts cleaned up.")


print("\n========== TEST SUMMARY ==========")

for name, status in results:
    print(f"{status}: {name}")

failed = [name for name, status in results if status == "FAIL"]

if failed:
    raise SystemExit(f"\n{len(failed)} test(s) failed.")

print("\nAll authentication tests passed.")
