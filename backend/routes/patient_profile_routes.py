import json
from datetime import date

from flask import Blueprint, jsonify, request, session

from backend.crypto.hybrid_encryption import HybridEncryption
from backend.extensions import db
from backend.models import PatientProfile
from backend.routes.patient_auth_routes import patient_login_required


patient_profile_bp = Blueprint(
    "patient_profile",
    __name__,
    url_prefix="/api/patient-profile"
)

ALLOWED_FIELDS = {
    "full_name",
    "date_of_birth",
    "gender",
    "phone",
    "address"
}

FIELD_LIMITS = {
    "full_name": 150,
    "date_of_birth": 10,
    "gender": 30,
    "phone": 25,
    "address": 500
}

ALLOWED_GENDERS = {
    "Male",
    "Female",
    "Prefer not to say"
}


def decrypt_profile(profile):
    """Mendekripsi data profil pasien."""

    encrypted_package = {
        "nonce": profile.nonce,
        "ciphertext": profile.encrypted_personal_data,
        "encrypted_aes_key": profile.encrypted_aes_key
    }

    decrypted_data = HybridEncryption.decrypt(
        encrypted_package
    )

    return json.loads(decrypted_data)


@patient_profile_bp.route("", methods=["GET"])
@patient_login_required
def get_my_profile():
    """Mengambil profil milik pasien yang sedang login."""

    patient_id = session["patient_id"]

    profile = PatientProfile.query.filter_by(
        patient_id=patient_id
    ).first()

    if not profile:
        return jsonify({
            "message": "Profile has not been created yet",
            "profile": None
        }), 200

    try:
        profile_data = decrypt_profile(profile)

        return jsonify({
            "profile": profile_data
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to retrieve profile"
        }), 500


@patient_profile_bp.route("", methods=["PUT"])
@patient_login_required
def save_my_profile():
    """Membuat atau memperbarui profil pasien sendiri."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request data"
        }), 400

    submitted_data = data.get("profile")

    if not isinstance(submitted_data, dict):
        return jsonify({
            "error": "Profile data must be an object"
        }), 400

    if not submitted_data:
        return jsonify({
            "error": "Profile data cannot be empty"
        }), 400

    unknown_fields = set(submitted_data.keys()) - ALLOWED_FIELDS

    if unknown_fields:
        return jsonify({
            "error": "Unsupported profile fields",
            "fields": sorted(unknown_fields)
        }), 400

    if any(
        not isinstance(value, str)
        for value in submitted_data.values()
    ):
        return jsonify({
            "error": "All profile values must be strings"
        }), 400

    # Normalize input and validate field lengths.
    profile_updates = {
        field: value.strip()
        for field, value in submitted_data.items()
    }

    for field, value in profile_updates.items():
        if len(value) > FIELD_LIMITS[field]:
            return jsonify({
                "error": f"{field} exceeds maximum length"
            }), 400

    # Validate date of birth.
    dob = profile_updates.get("date_of_birth")

    if dob:
        try:
            if len(dob) != 10:
                raise ValueError

            parsed_dob = date.fromisoformat(dob)

            if parsed_dob.isoformat() != dob:
                raise ValueError

            if parsed_dob > date.today():
                raise ValueError

        except ValueError:
            return jsonify({
                "error": "Date of birth must be a valid date in YYYY-MM-DD format and cannot be in the future"
            }), 400

    # Validate gender.
    gender = profile_updates.get("gender")

    if gender and gender not in ALLOWED_GENDERS:
        return jsonify({
            "error": "Invalid gender selection"
        }), 400

    patient_id = session["patient_id"]

    try:
        profile = PatientProfile.query.filter_by(
            patient_id=patient_id
        ).first()

        # Preserve existing data when updating only some fields.
        if profile:
            existing_data = decrypt_profile(profile)
        else:
            existing_data = {}

        existing_data.update(profile_updates)

        plaintext = json.dumps(
            existing_data,
            ensure_ascii=False
        )

        encrypted_package = HybridEncryption.encrypt(
            plaintext
        )

        if profile:
            profile.encrypted_personal_data = (
                encrypted_package["ciphertext"]
            )
            profile.encrypted_aes_key = (
                encrypted_package["encrypted_aes_key"]
            )
            profile.nonce = encrypted_package["nonce"]

        else:
            profile = PatientProfile(
                patient_id=patient_id,
                encrypted_personal_data=(
                    encrypted_package["ciphertext"]
                ),
                encrypted_aes_key=(
                    encrypted_package["encrypted_aes_key"]
                ),
                nonce=encrypted_package["nonce"]
            )

            db.session.add(profile)

        db.session.commit()

        return jsonify({
            "message": "Profile saved successfully",
            "profile": existing_data
        }), 200

    except Exception:
        db.session.rollback()
        # Detail remains in the server log, not exposed to the client.
        from flask import current_app
        current_app.logger.exception(
            "Unable to save patient profile"
        )

        return jsonify({
            "error": "Unable to save profile"
        }), 500
