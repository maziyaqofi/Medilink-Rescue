import json
from uuid import uuid4

from backend.app import create_app
from backend.extensions import db
from backend.models import Patient, PatientProfile


app = create_app()
app.config["TESTING"] = True

suffix = uuid4().hex[:8]

accounts = [
    {
        "email": f"profile1_{suffix}@example.test",
        "username": f"profile1_{suffix}",
        "password": "TestPassword123!",
        "profile": {
            "full_name": "Patient One",
            "date_of_birth": "2000-05-15",
            "gender": "Female",
            "phone": "081234567890",
            "address": "Semarang, Indonesia"
        }
    },
    {
        "email": f"profile2_{suffix}@example.test",
        "username": f"profile2_{suffix}",
        "password": "TestPassword456!",
        "profile": {
            "full_name": "Patient Two",
            "date_of_birth": "1998-10-20",
            "gender": "Male",
            "phone": "081234567891",
            "address": "Demak, Indonesia"
        }
    }
]

results = []


def check(name, condition):
    status = "PASS" if condition else "FAIL"
    results.append((name, status))
    print(f"[{status}] {name}")


client_1 = app.test_client()
client_2 = app.test_client()


try:
    # 1. Register two patient accounts.
    for index, account in enumerate(accounts, start=1):
        response = app.test_client().post(
            "/api/patient-auth/register",
            json={
                "email": account["email"],
                "username": account["username"],
                "password": account["password"]
            }
        )

        check(
            f"Register patient {index}",
            response.status_code == 201
        )

    # 2. Login both patients.
    for index, (client, account) in enumerate(
        zip([client_1, client_2], accounts),
        start=1
    ):
        response = client.post(
            "/api/patient-auth/login",
            json={
                "identifier": account["email"],
                "password": account["password"]
            }
        )

        check(
            f"Login patient {index}",
            response.status_code == 200
        )

    # 3. Patient without login cannot access profile.
    anonymous_client = app.test_client()

    response = anonymous_client.get("/api/patient-profile")

    check(
        "Unauthenticated profile access rejected",
        response.status_code == 401
    )

    # 4. Both patients save their own profiles.
    for index, (client, account) in enumerate(
        zip([client_1, client_2], accounts),
        start=1
    ):
        response = client.put(
            "/api/patient-profile",
            json={"profile": account["profile"]}
        )

        check(
            f"Patient {index} saves own profile",
            response.status_code == 200
        )

    # 5. Verify each patient retrieves their own profile.
    for index, (client, account) in enumerate(
        zip([client_1, client_2], accounts),
        start=1
    ):
        response = client.get("/api/patient-profile")
        data = response.get_json()

        check(
            f"Patient {index} retrieves own profile",
            response.status_code == 200
            and data["profile"] == account["profile"]
        )

    # 6. Verify database stores encrypted data.
    with app.app_context():
        for index, account in enumerate(accounts, start=1):
            patient = Patient.query.filter_by(
                email=account["email"]
            ).first()

            profile = PatientProfile.query.filter_by(
                patient_id=patient.id
            ).first()

            check(
                f"Patient {index} profile is encrypted",
                profile is not None
                and profile.encrypted_personal_data
                != json.dumps(account["profile"], ensure_ascii=False)
                and profile.encrypted_aes_key
                and profile.nonce
            )

            check(
                f"Patient {index} plaintext is absent from ciphertext",
                account["profile"]["full_name"]
                not in profile.encrypted_personal_data
            )

    # 7. Verify profile isolation.
    response_1 = client_1.get("/api/patient-profile")
    response_2 = client_2.get("/api/patient-profile")

    profile_1 = response_1.get_json()["profile"]
    profile_2 = response_2.get_json()["profile"]

    check(
        "Patient 1 cannot see patient 2 data",
        profile_1 == accounts[0]["profile"]
        and profile_1 != accounts[1]["profile"]
    )

    check(
        "Patient 2 cannot see patient 1 data",
        profile_2 == accounts[1]["profile"]
        and profile_2 != accounts[0]["profile"]
    )

    # 8. Update patient 1 profile.
    updated_profile = {
        **accounts[0]["profile"],
        "address": "Updated address, Semarang"
    }

    response = client_1.put(
        "/api/patient-profile",
        json={"profile": updated_profile}
    )

    check(
        "Patient 1 updates own profile",
        response.status_code == 200
    )

    response = client_1.get("/api/patient-profile")
    updated_data = response.get_json()["profile"]

    check(
        "Updated profile is retrieved correctly",
        updated_data == updated_profile
    )

    response = client_2.get("/api/patient-profile")
    patient_2_data = response.get_json()["profile"]

    check(
        "Patient 2 profile remains unchanged",
        patient_2_data == accounts[1]["profile"]
    )

    # 9. Reject unsupported fields.
    response = client_1.put(
        "/api/patient-profile",
        json={
            "profile": {
                "full_name": "Patient One",
                "password_hash": "malicious-value"
            }
        }
    )

    check(
        "Unsupported fields rejected",
        response.status_code == 400
    )

    # 10. Logout patient 1.
    response = client_1.post("/api/patient-auth/logout")

    check(
        "Patient 1 logout",
        response.status_code == 200
    )

    response = client_1.get("/api/patient-profile")

    check(
        "Patient 1 cannot access profile after logout",
        response.status_code == 401
    )

    response = client_2.get("/api/patient-profile")

    check(
        "Patient 2 session remains active",
        response.status_code == 200
    )

finally:
    # Remove only accounts created by this test.
    with app.app_context():
        patient_emails = [account["email"] for account in accounts]

        patients = Patient.query.filter(
            Patient.email.in_(patient_emails)
        ).all()

        patient_ids = [patient.id for patient in patients]

        if patient_ids:
            PatientProfile.query.filter(
                PatientProfile.patient_id.in_(patient_ids)
            ).delete(synchronize_session=False)

            Patient.query.filter(
                Patient.id.in_(patient_ids)
            ).delete(synchronize_session=False)

        db.session.commit()

    print("\nTemporary test accounts and profiles cleaned up.")


print("\n========== PROFILE TEST SUMMARY ==========")

for name, status in results:
    print(f"{status}: {name}")

failed = [name for name, status in results if status == "FAIL"]

if failed:
    raise SystemExit(f"\n{len(failed)} test(s) failed.")

print("\nAll profile security tests passed.")