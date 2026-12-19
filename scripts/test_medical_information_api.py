import json
from uuid import uuid4

from backend.app import create_app
from backend.extensions import db
from backend.models import Patient, PatientMedicalInformation


app = create_app()
app.config["TESTING"] = True

suffix = uuid4().hex[:8]

accounts = [
    {
        "email": f"medical1_{suffix}@example.test",
        "username": f"medical1_{suffix}",
        "password": "TestPassword123!",
        "medical": {
            "conditions": [
                {
                    "name": "Test Condition A",
                    "diagnosed_date": "2024-01-10",
                    "notes": "Test only"
                }
            ],
            "allergies": [
                {
                    "allergen": "Test Allergen A",
                    "reaction": "Test reaction",
                    "severity": "Mild"
                }
            ],
            "medications": [
                {
                    "name": "Test Medicine A",
                    "dosage": "Test dosage",
                    "frequency": "Once daily"
                }
            ],
            "medical_history": [
                {
                    "title": "Test Medical History A",
                    "date": "2023-05-10",
                    "description": "Test only"
                }
            ],
            "additional_notes": "Temporary test data A"
        }
    },
    {
        "email": f"medical2_{suffix}@example.test",
        "username": f"medical2_{suffix}",
        "password": "TestPassword456!",
        "medical": {
            "conditions": [
                {
                    "name": "Test Condition B",
                    "diagnosed_date": "2022-03-15",
                    "notes": "Test only"
                }
            ],
            "allergies": [],
            "medications": [],
            "medical_history": [],
            "additional_notes": "Temporary test data B"
        }
    }
]

results = []


def check(name, condition):
    status = "PASS" if condition else "FAIL"
    results.append((name, status))
    print(f"[{status}] {name}")

def get_csrf_headers(client):
    response = client.get("/api/csrf-token")

    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to obtain CSRF token: "
            f"{response.status_code} {response.get_json()}"
        )

    token = response.get_json()["csrf_token"]

    return {"X-CSRFToken": token}


client_1 = app.test_client()
client_2 = app.test_client()

try:
    # 1. Register temporary patient accounts.
    for index, (client, account) in enumerate(
        zip([client_1, client_2], accounts),
        start=1
    ):
        csrf_headers = get_csrf_headers(client)

        response = client.post(
            "/api/patient-auth/register",
            json={
                "email": account["email"],
                "username": account["username"],
                "password": account["password"]
            },
            headers=csrf_headers
        )

        print(
            "REGISTER RESPONSE:",
            response.status_code,
            response.get_json()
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
        csrf_headers = get_csrf_headers(client)
        response = client.post(
            "/api/patient-auth/login",
            json={
                "identifier": account["email"],
                "password": account["password"]
            },
            headers=csrf_headers
        )

        check(
            f"Login patient {index}",
            response.status_code == 200
        )

    # 3. Reject unauthenticated access.
    anonymous_client = app.test_client()

    response = anonymous_client.get(
        "/api/patient-medical-information"
    )

    check(
        "Unauthenticated access rejected",
        response.status_code == 401
    )

    # 4. Save medical information.
    for index, (client, account) in enumerate(
        zip([client_1, client_2], accounts),
        start=1
    ):
        response = client.put(
            "/api/patient-medical-information",
            json={
                "medical_information": account["medical"]
            },
            headers=get_csrf_headers(client)
        )

        check(
            f"Patient {index} saves medical information",
            response.status_code == 200
        )

    # 5. Retrieve and compare medical information.
    for index, (client, account) in enumerate(
        zip([client_1, client_2], accounts),
        start=1
    ):
        response = client.get(
            "/api/patient-medical-information"
        )

        data = response.get_json()

        check(
            f"Patient {index} retrieves own medical information",
            response.status_code == 200
            and data["medical_information"] == account["medical"]
        )

    # 6. Verify encrypted database storage.
    with app.app_context():
        for index, account in enumerate(accounts, start=1):
            patient = Patient.query.filter_by(
                email=account["email"]
            ).first()

            if patient is None:
                check(
                    f"Patient {index} data is encrypted",
                    False
                )
                continue

            record = PatientMedicalInformation.query.filter_by(
                patient_id=patient.id
            ).first()

            plaintext = json.dumps(
                account["medical"],
                ensure_ascii=False
            )

            check(
                f"Patient {index} data is encrypted",
                record is not None
                and record.encrypted_medical_data != plaintext
                and bool(record.encrypted_aes_key)
                and bool(record.nonce)
            )

    # 7. Update patient 1 medical information.
    updated_medical = {
        **accounts[0]["medical"],
        "additional_notes": "Updated temporary test data"
    }

    response = client_1.put(
        "/api/patient-medical-information",
        json={
            "medical_information": updated_medical
        },
        headers=get_csrf_headers(client_1)
    )

    check(
        "Patient 1 updates medical information",
        response.status_code == 200
    )

    response = client_1.get(
        "/api/patient-medical-information"
    )

    check(
        "Updated medical information retrieved",
        response.status_code == 200
        and response.get_json()["medical_information"]
        == updated_medical
    )

    # 8. Verify patient 2 data remains unchanged.
    response = client_2.get(
        "/api/patient-medical-information"
    )

    check(
        "Patient 2 data remains isolated",
        response.status_code == 200
        and response.get_json()["medical_information"]
        == accounts[1]["medical"]
    )

    # 9. Reject unsupported fields.
    invalid_data = {
        **accounts[0]["medical"],
        "password_hash": "malicious-value"
    }

    response = client_1.put(
        "/api/patient-medical-information",
        json={
            "medical_information": invalid_data
        },
        headers=get_csrf_headers(client_1)
    )

    check(
        "Unsupported fields rejected",
        response.status_code == 400
    )

    # 10. Reject invalid category structure.
    invalid_data = {
        **accounts[0]["medical"],
        "conditions": "not-a-list"
    }

    response = client_1.put(
        "/api/patient-medical-information",
        json={
            "medical_information": invalid_data
        },
        headers=get_csrf_headers(client_1)
    )

    check(
        "Invalid medical structure rejected",
        response.status_code == 400
    )

    # 11. Logout patient 1.
    response = client_1.post(
        "/api/patient-auth/logout",
        headers=get_csrf_headers(client_1)
    )

    check(
        "Patient 1 logout",
        response.status_code == 200
    )

    response = client_1.get(
        "/api/patient-medical-information"
    )

    check(
        "Access after logout rejected",
        response.status_code == 401
    )

    response = client_2.get(
        "/api/patient-medical-information"
    )

    check(
        "Patient 2 session remains active",
        response.status_code == 200
    )

finally:
    # Remove only temporary accounts created by this test.
    with app.app_context():
        patient_emails = [
            account["email"] for account in accounts
        ]

        patients = Patient.query.filter(
            Patient.email.in_(patient_emails)
        ).all()

        patient_ids = [
            patient.id for patient in patients
        ]

        if patient_ids:
            PatientMedicalInformation.query.filter(
                PatientMedicalInformation.patient_id.in_(
                    patient_ids
                )
            ).delete(synchronize_session=False)

            Patient.query.filter(
                Patient.id.in_(patient_ids)
            ).delete(synchronize_session=False)

        db.session.commit()

    print("\nTemporary test accounts and medical records cleaned up.")

print("\n========== MEDICAL INFORMATION TEST SUMMARY ==========")

for name, status in results:
    print(f"{status}: {name}")

failed = [
    name for name, status in results
    if status == "FAIL"
]

if failed:
    raise SystemExit(f"\n{len(failed)} test(s) failed.")

print("\nAll medical information API tests passed.")
