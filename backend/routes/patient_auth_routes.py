import re
from functools import wraps

from flask import Blueprint, jsonify, request, session
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from backend.extensions import db
from backend.models import Patient
from backend.extensions import limiter

patient_auth_bp = Blueprint(
    "patient_auth",
    __name__,
    url_prefix="/api/patient-auth"
)

def patient_login_required(function):
    """Memastikan endpoint hanya dapat diakses pasien yang login."""

    @wraps(function)
    def wrapper(*args, **kwargs):
        patient_id = session.get("patient_id")

        if not patient_id:
            return jsonify({
                "error": "Authentication required"
            }), 401

        patient = db.session.get(Patient, patient_id)

        if not patient or not patient.is_active:
            session.clear()

            return jsonify({
                "error": "Invalid or inactive session"
            }), 401

        return function(*args, **kwargs)

    return wrapper


@patient_auth_bp.route("/register", methods=["POST"])
@limiter.limit("3 per hour")
def register_patient():
    """Mendaftarkan akun pasien baru."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    email = data.get("email")
    username = data.get("username")
    password = data.get("password")

    if not all(isinstance(value, str) for value in (
        email, username, password
    )):
        return jsonify({
            "error": "Email, username, and password are required"
        }), 400

    email = email.strip().lower()
    username = username.strip().lower()

    if not email or len(email) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return jsonify({"error": "Invalid email address"}), 400

    if not re.fullmatch(r"[a-z0-9_]{3,50}", username):
        return jsonify({
            "error": (
                "Username must contain 3-50 characters "
                "using lowercase letters, numbers, or underscores"
            )
        }), 400

    if len(password) < 12:
        return jsonify({
            "error": "Password must contain at least 12 characters"
        }), 400

    if len(password) > 128:
        return jsonify({
            "error": "Password is too long"
        }), 400

    existing_patient = Patient.query.filter(
        or_(
            Patient.email == email,
            Patient.username == username
        )
    ).first()

    if existing_patient:
        return jsonify({
            "error": "Email or username is already registered"
        }), 409

    patient = Patient(
        email=email,
        username=username
    )

    patient.set_password(password)

    try:
        db.session.add(patient)
        db.session.commit()

        return jsonify({
            "message": "Patient account created successfully",
            "patient": {
                "id": patient.id,
                "email": patient.email,
                "username": patient.username
            }
        }), 201

    except IntegrityError:
        db.session.rollback()

        return jsonify({
            "error": "Email or username is already registered"
        }), 409

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to create patient account"
        }), 500

@patient_auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login_patient():
    """Login menggunakan email atau username."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    identifier = data.get("identifier")
    password = data.get("password")

    if not isinstance(identifier, str) or not isinstance(
        password, str
    ):
        return jsonify({
            "error": "Identifier and password are required"
        }), 400

    identifier = identifier.strip().lower()

    patient = Patient.query.filter(
        or_(
            Patient.email == identifier,
            Patient.username == identifier
        )
    ).first()

    if (
        not patient
        or not patient.is_active
        or not patient.verify_password(password)
    ):
        return jsonify({
            "error": "Invalid email/username or password"
        }), 401

    # Hapus sesi sebelumnya sebelum membuat sesi pasien.
    session.clear()
    session.permanent = True
    session["patient_id"] = patient.id

    return jsonify({
        "message": "Login successful",
        "patient": {
            "id": patient.id,
            "email": patient.email,
            "username": patient.username
        }
    }), 200


@patient_auth_bp.route("/logout", methods=["POST"])
@patient_login_required
def logout_patient():
    """Mengakhiri sesi pasien."""

    session.clear()

    return jsonify({
        "message": "Logout successful"
    }), 200


@patient_auth_bp.route("/me", methods=["GET"])
@patient_login_required
def current_patient():
    """Mengambil identitas pasien dari sesi aktif."""

    patient = db.session.get(
        Patient,
        session["patient_id"]
    )

    return jsonify({
        "patient": {
            "id": patient.id,
            "email": patient.email,
            "username": patient.username
        }
    }), 200
