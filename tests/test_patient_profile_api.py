import pytest

from backend.app import create_app
from backend.extensions import db
from backend.models import Patient, PatientProfile

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def authenticated_client(client):
    with client.application.app_context():
        patient = Patient(
            email="profile_test@example.com",
            username="profile_test"
        )
        patient.set_password("TestPassword123!")

        db.session.add(patient)
        db.session.commit()

        patient_id = patient.id

    with client.session_transaction() as session:
        session["patient_id"] = patient_id

    return client, patient_id


def test_get_empty_profile(authenticated_client):
    client, _ = authenticated_client

    response = client.get("/api/patient-profile")

    assert response.status_code == 200
    assert response.json["profile"] is None


def test_create_profile(authenticated_client):
    client, _ = authenticated_client

    response = client.put(
        "/api/patient-profile",
        json={
            "profile": {
                "full_name": "Patient Test",
                "date_of_birth": "2000-05-15",
                "gender": "Female",
                "phone": "08123456789",
                "address": "Semarang"
            }
        }
    )

    assert response.status_code == 200

    saved = client.get("/api/patient-profile")

    assert saved.json["profile"]["full_name"] == "Patient Test"


def test_partial_update_preserves_existing_data(
    authenticated_client
):
    client, _ = authenticated_client

    client.put(
        "/api/patient-profile",
        json={
            "profile": {
                "full_name": "Patient Test",
                "phone": "08123456789"
            }
        }
    )

    response = client.put(
        "/api/patient-profile",
        json={
            "profile": {
                "phone": "08987654321"
            }
        }
    )

    assert response.status_code == 200

    saved = client.get("/api/patient-profile").json["profile"]

    assert saved["full_name"] == "Patient Test"
    assert saved["phone"] == "08987654321"


@pytest.mark.parametrize(
    "dob",
    ["2000-02-30", "15-05-2000", "2050-01-01"]
)
def test_invalid_date_of_birth(authenticated_client, dob):
    client, _ = authenticated_client

    response = client.put(
        "/api/patient-profile",
        json={
            "profile": {
                "date_of_birth": dob
            }
        }
    )

    assert response.status_code == 400


def test_invalid_gender(authenticated_client):
    client, _ = authenticated_client

    response = client.put(
        "/api/patient-profile",
        json={
            "profile": {
                "gender": "Other"
            }
        }
    )

    assert response.status_code == 400


def test_unauthenticated_access(client):
    response = client.get("/api/patient-profile")

    assert response.status_code == 401