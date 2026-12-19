import json

from flask import Blueprint, jsonify, request, session, current_app

from backend.crypto.hybrid_encryption import HybridEncryption
from backend.extensions import db, limiter
from backend.models import PatientMedicalInformation
from backend.routes.patient_auth_routes import patient_login_required


patient_medical_information_bp = Blueprint(
    "patient_medical_information",
    __name__,
    url_prefix="/api/patient-medical-information"
)


ALLOWED_FIELDS = {
    "conditions",
    "allergies",
    "medications",
    "medical_history",
    "additional_notes"
}

MAX_ITEMS_PER_CATEGORY = 100
MAX_ITEM_FIELDS = 15
MAX_FIELD_LENGTH = 1000
MAX_NOTES_LENGTH = 5000
MAX_PAYLOAD_SIZE = 100_000


def validate_medical_data(data):
    """Memvalidasi struktur data medis sebelum dienkripsi."""

    if not isinstance(data, dict):
        return "Medical information must be an object"

    if set(data.keys()) != ALLOWED_FIELDS:
        return "Medical information fields are incomplete or unsupported"

    for category in (
        "conditions",
        "allergies",
        "medications",
        "medical_history"
    ):
        items = data[category]

        if not isinstance(items, list):
            return f"{category} must be a list"

        if len(items) > MAX_ITEMS_PER_CATEGORY:
            return f"{category} exceeds the maximum number of items"

        for item in items:
            if not isinstance(item, dict) or not item:
                return f"Each item in {category} must be a non-empty object"

            if len(item) > MAX_ITEM_FIELDS:
                return f"An item in {category} has too many fields"

            for key, value in item.items():
                if not isinstance(key, str) or not key.strip():
                    return f"Invalid field name in {category}"

                if not isinstance(value, str):
                    return f"All fields in {category} must contain text"

                if len(value) > MAX_FIELD_LENGTH:
                    return f"A field in {category} exceeds the maximum length"

    notes = data["additional_notes"]

    if not isinstance(notes, str):
        return "Additional notes must be text"

    if len(notes) > MAX_NOTES_LENGTH:
        return "Additional notes exceed the maximum length"

    try:
        serialized = json.dumps(data, ensure_ascii=False)
    except (TypeError, ValueError):
        return "Invalid medical information format"

    if len(serialized.encode("utf-8")) > MAX_PAYLOAD_SIZE:
        return "Medical information payload is too large"

    return None


def decrypt_medical_information(record):
    """Mendekripsi data medis pasien."""

    encrypted_package = {
        "nonce": record.nonce,
        "ciphertext": record.encrypted_medical_data,
        "encrypted_aes_key": record.encrypted_aes_key
    }

    plaintext = HybridEncryption.decrypt(encrypted_package)

    return json.loads(plaintext)


def empty_medical_information():
    """Struktur default ketika pasien belum memiliki data medis."""

    return {
        "conditions": [],
        "allergies": [],
        "medications": [],
        "medical_history": [],
        "additional_notes": ""
    }


@patient_medical_information_bp.route("", methods=["GET"])
@patient_login_required
def get_medical_information():
    """Mengambil data medis pasien yang sedang login."""

    patient_id = session["patient_id"]

    record = PatientMedicalInformation.query.filter_by(
        patient_id=patient_id
    ).first()

    if not record:
        return jsonify({
            "success": True,
            "medical_information": empty_medical_information()
        }), 200

    try:
        medical_data = decrypt_medical_information(record)

        return jsonify({
            "success": True,
            "medical_information": medical_data
        }), 200

    except Exception:
        current_app.logger.exception(
            "Unable to retrieve patient medical information"
        )

        return jsonify({
            "success": False,
            "error": "Unable to retrieve medical information"
        }), 500


@patient_medical_information_bp.route("", methods=["PUT"])
@patient_login_required
@limiter.limit("20 per hour")
def save_medical_information():
    """Menyimpan atau memperbarui data medis pasien."""

    request_data = request.get_json(silent=True)

    if not isinstance(request_data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid request data"
        }), 400

    medical_data = request_data.get("medical_information")

    validation_error = validate_medical_data(medical_data)

    if validation_error:
        return jsonify({
            "success": False,
            "error": validation_error
        }), 400

    patient_id = session["patient_id"]

    try:
        record = PatientMedicalInformation.query.filter_by(
            patient_id=patient_id
        ).first()

        plaintext = json.dumps(
            medical_data,
            ensure_ascii=False
        )

        encrypted_package = HybridEncryption.encrypt(plaintext)

        if record:
            record.encrypted_medical_data = (
                encrypted_package["ciphertext"]
            )
            record.encrypted_aes_key = (
                encrypted_package["encrypted_aes_key"]
            )
            record.nonce = encrypted_package["nonce"]

        else:
            record = PatientMedicalInformation(
                patient_id=patient_id,
                encrypted_medical_data=(
                    encrypted_package["ciphertext"]
                ),
                encrypted_aes_key=(
                    encrypted_package["encrypted_aes_key"]
                ),
                nonce=encrypted_package["nonce"]
            )

            db.session.add(record)

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Medical information saved successfully"
        }), 200

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Unable to save patient medical information"
        )

        return jsonify({
            "success": False,
            "error": "Unable to save medical information"
        }), 500
