import json

from flask import Blueprint, request, jsonify, send_file

from backend.extensions import db
from backend.models import Patient
from backend.crypto.hybrid_encryption import HybridEncryption

# Mengimpor decorator untuk membatasi akses endpoint
from backend.routes.auth_routes import login_required

# Generator token unik untuk QR Code pasien
from backend.crypto.qr_generator import generate_qr_token, generate_qr_image

patient_bp = Blueprint("patients", __name__, url_prefix="/api/patients")

@patient_bp.route("", methods=["POST"])
@login_required
def create_patient():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    patient_code = data.get("patient_code")
    medical_data = data.get("medical_data")

    # Mengambil pengaturan persetujuan publik.
    consent = data.get("consent", {})

    # Memastikan data persetujuan berbentuk object.
    if not isinstance(consent, dict):
        return jsonify({"error": "Invalid consent data"}), 400

    # Memastikan seluruh nilai persetujuan berupa boolean.
    consent_fields = [
        "patient_name",
        "guardian_name",
        "guardian_phone"
    ]

    if any(
        key in consent and type(consent[key]) is not bool
        for key in consent_fields
    ):
        return jsonify({"error": "Consent values must be boolean"}), 400

    if not patient_code or not isinstance(medical_data, dict):
        return jsonify({"error": "Invalid patient data"}), 400

    if medical_data.get("patient_code") != patient_code:
        return jsonify({"error": "Patient code mismatch"}), 400

    if Patient.query.filter_by(patient_code=patient_code).first():
        return jsonify({"error": "Patient already exists"}), 409

    try:
        plaintext = json.dumps(medical_data)

        encrypted = HybridEncryption.encrypt(plaintext)

        # Membuat token QR unik untuk pasien
        qr_token = generate_qr_token()

        # Menyimpan data pasien dan token QR ke database
        patient = Patient(
            patient_code=patient_code,
            qr_token=qr_token,

            # Data medis terenkripsi.
            encrypted_medical_data=encrypted["ciphertext"],
            encrypted_aes_key=encrypted["encrypted_aes_key"],
            nonce=encrypted["nonce"],

            # Menyimpan persetujuan informasi publik.
            consent_patient_name=consent.get("patient_name", False),
            consent_guardian_name=consent.get("guardian_name", False),
            consent_guardian_phone=consent.get("guardian_phone", False)
        )


        db.session.add(patient)
        db.session.commit()

        return jsonify({
            "message": "Patient data encrypted and saved",
            "patient_code": patient_code,
            "qr_token": qr_token,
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



@patient_bp.route("/<patient_code>/qr", methods=["GET"])
@login_required
def get_patient_qr(patient_code):
    """
    Menghasilkan QR Code pasien.
    Endpoint hanya dapat diakses oleh Medical Staff yang sudah login.
    """

    # Mencari pasien berdasarkan patient_code
    patient = Patient.query.filter_by(
        patient_code=patient_code
    ).first()

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    try:
        # Membuat token untuk pasien lama yang belum memilikinya
        if not patient.qr_token:
            patient.qr_token = generate_qr_token()
            db.session.commit()

        # Membuat URL halaman emergency
        emergency_url = (
            f"{request.host_url.rstrip('/')}"
            f"/emergency/{patient.qr_token}"
        )

        # Menghasilkan gambar QR Code dalam memory
        qr_image = generate_qr_image(emergency_url)

        # Mengirim gambar PNG ke frontend
        return send_file(
            qr_image,
            mimetype="image/png",
            download_name=f"QR-{patient_code}.png",
            as_attachment=False
        )

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to generate patient QR Code"
        }), 500




@patient_bp.route("/emergency/<qr_token>", methods=["GET"])
def emergency_access(qr_token):
    """
    Menampilkan informasi darurat berdasarkan QR Token
    dan persetujuan pasien.
    """

    from flask import current_app

    # Memvalidasi QR Token.
    patient = Patient.query.filter_by(
        qr_token=qr_token
    ).first()

    if not patient:
        return jsonify({
            "error": "Invalid or expired QR Code"
        }), 404

    try:
        # Mendekripsi data pasien hanya di backend.
        encrypted_package = {
            "algorithm": "AES-256-GCM + RSA-OAEP",
            "nonce": patient.nonce,
            "ciphertext": patient.encrypted_medical_data,
            "encrypted_aes_key": patient.encrypted_aes_key
        }

        plaintext = HybridEncryption.decrypt(encrypted_package)
        medical_data = json.loads(plaintext)

        # Mengambil data sesuai persetujuan pasien.
        public_data = {
            "hospital_name": current_app.config["HOSPITAL_NAME"],
            "hospital_phone": current_app.config["HOSPITAL_PHONE"],

            "patient_name": (
                medical_data.get("patient_name")
                if patient.consent_patient_name else None
            ),

            "guardian_name": (
                medical_data.get("guardian_name")
                if patient.consent_guardian_name else None
            ),

            "guardian_phone": (
                medical_data.get("emergency_phone")
                if patient.consent_guardian_phone else None
            )
        }

        return jsonify({
            "message": "Emergency information retrieved",
            "data": public_data
        }), 200

    except Exception:
        return jsonify({
            "error": "Unable to retrieve emergency information"
        }), 500


@patient_bp.route("", methods=["GET"])
@login_required
def get_all_patients():
    """
    Mengambil daftar pasien untuk Medical Staff.
    Hanya mengembalikan informasi ringkas,
    bukan seluruh rekam medis pasien.
    """

    patients = Patient.query.order_by(
        Patient.created_at.desc()
    ).all()

    patient_list = []

    try:
        for patient in patients:

            # Data medis didekripsi hanya di backend.
            encrypted_package = {
                "algorithm": "AES-256-GCM + RSA-OAEP",
                "nonce": patient.nonce,
                "ciphertext": patient.encrypted_medical_data,
                "encrypted_aes_key": patient.encrypted_aes_key
            }

            plaintext = HybridEncryption.decrypt(encrypted_package)
            medical_data = json.loads(plaintext)

            # Hanya mengambil informasi ringkas untuk daftar pasien.
            patient_list.append({
                "patient_code": patient.patient_code,
                "patient_name": medical_data.get("patient_name", "-"),
                "blood_type": medical_data.get("blood_type", "-"),
                "created_at": (
                    patient.created_at.isoformat()
                    if patient.created_at else None
                )
            })

        return jsonify({
            "message": "Patient list retrieved successfully",
            "total": len(patient_list),
            "patients": patient_list
        }), 200

    except Exception:
        return jsonify({
            "error": "Unable to retrieve patient list"
        }), 500
