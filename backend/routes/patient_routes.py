
import json

from flask import Blueprint, request, jsonify

from backend.extensions import db
from backend.models import Patient
from backend.crypto.hybrid_encryption import HybridEncryption

# Mengimpor decorator untuk membatasi akses endpoint
from backend.routes.auth_routes import login_required

patient_bp = Blueprint("patients", __name__, url_prefix="/api/patients")


@patient_bp.route("", methods=["POST"])
@login_required
def create_patient():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    patient_code = data.get("patient_code")
    medical_data = data.get("medical_data")

    if not patient_code or not isinstance(medical_data, dict):
        return jsonify({"error": "Invalid patient data"}), 400

    if medical_data.get("patient_code") != patient_code:
        return jsonify({"error": "Patient code mismatch"}), 400

    if Patient.query.filter_by(patient_code=patient_code).first():
        return jsonify({"error": "Patient already exists"}), 409

    try:
        plaintext = json.dumps(medical_data)

        encrypted = HybridEncryption.encrypt(plaintext)

        patient = Patient(
            patient_code=patient_code,
            encrypted_medical_data=encrypted["ciphertext"],
            encrypted_aes_key=encrypted["encrypted_aes_key"],
            nonce=encrypted["nonce"]
        )

        db.session.add(patient)
        db.session.commit()

        return jsonify({
            "message": "Patient data encrypted and saved",
            "patient_code": patient_code,
            "encryption": encrypted["algorithm"]
        }), 201

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to save patient data"}), 500


@patient_bp.route("/<patient_code>", methods=["GET"])
@login_required
def get_patient(patient_code):
    patient = Patient.query.filter_by(
        patient_code=patient_code
    ).first()

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    try:
        encrypted_package = {
            "algorithm": "AES-256-GCM + RSA-OAEP",
            "nonce": patient.nonce,
            "ciphertext": patient.encrypted_medical_data,
            "encrypted_aes_key": patient.encrypted_aes_key
        }

        plaintext = HybridEncryption.decrypt(encrypted_package)

        return jsonify({
            "message": "Medical data decrypted successfully",
            "patient_code": patient.patient_code,
            "medical_data": json.loads(plaintext)
        }), 200

    except Exception:
        return jsonify({"error": "Unable to decrypt patient data"}), 500
