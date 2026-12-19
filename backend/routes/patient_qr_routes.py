import base64
import io
import secrets
from datetime import datetime, timezone

import qrcode
from flask import (
    Blueprint,
    jsonify,
    session,
    current_app
)
from sqlalchemy.exc import IntegrityError

from backend.extensions import db, limiter
from backend.models import PatientQRCode
from backend.routes.patient_auth_routes import patient_login_required


patient_qr_bp = Blueprint(
    "patient_qr",
    __name__,
    url_prefix="/api/patient-qr"
)


def generate_secure_token():
    """Membuat token acak yang aman secara kriptografis."""
    return secrets.token_urlsafe(32)


def get_emergency_base_url():
    """Mengambil base URL akses darurat."""
    return current_app.config.get(
        "EMERGENCY_BASE_URL",
        "http://127.0.0.1:5001/emergency"
    ).rstrip("/")


def create_qr_image(data):
    """Membuat QR Code PNG dalam format Base64."""

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )

    qr.add_data(data)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    image_buffer = io.BytesIO()
    image.save(image_buffer, format="PNG")

    encoded_image = base64.b64encode(
        image_buffer.getvalue()
    ).decode("utf-8")

    return encoded_image


@patient_qr_bp.route("/generate", methods=["POST"])
@patient_login_required
@limiter.limit("5 per hour")
def generate_qr():
    """Membuat QR Code baru untuk pasien."""

    patient_id = session.get("patient_id")

    active_qr_codes = PatientQRCode.query.filter_by(
        patient_id=patient_id,
        is_active=True
    ).all()

    now = datetime.now(timezone.utc)

    for qr in active_qr_codes:
        qr.is_active = False
        qr.revoked_at = now

    token = generate_secure_token()
    token_hash = PatientQRCode.hash_token(token)

    emergency_url = (
        f"{get_emergency_base_url()}/{token}"
    )

    try:
        qr_image = create_qr_image(emergency_url)

        new_qr = PatientQRCode(
            patient_id=patient_id,
            token_hash=token_hash,
            is_active=True
        )

        db.session.add(new_qr)
        db.session.commit()

    except (IntegrityError, Exception):
        db.session.rollback()

        current_app.logger.exception(
            "Failed to generate patient QR Code"
        )

        return jsonify({
            "success": False,
            "error": "Failed to generate QR Code"
        }), 500

    return jsonify({
        "success": True,
        "message": "QR Code generated successfully",
        "qr_url": emergency_url,
        "qr_image": f"data:image/png;base64,{qr_image}",
        "created_at": new_qr.created_at.isoformat()
    }), 201


@patient_qr_bp.route("/revoke", methods=["POST"])
@patient_login_required
def revoke_qr():
    """Menonaktifkan QR Code aktif milik pasien."""

    patient_id = session.get("patient_id")

    active_qr_codes = PatientQRCode.query.filter_by(
        patient_id=patient_id,
        is_active=True
    ).all()

    if not active_qr_codes:
        return jsonify({
            "success": False,
            "message": "No active QR Code found"
        }), 404

    now = datetime.now(timezone.utc)

    for qr in active_qr_codes:
        qr.is_active = False
        qr.revoked_at = now

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "QR Code revoked successfully"
    }), 200


@patient_qr_bp.route("/status", methods=["GET"])
@patient_login_required
def qr_status():
    """Memeriksa status QR Code pasien."""

    patient_id = session.get("patient_id")

    active_qr = PatientQRCode.query.filter_by(
        patient_id=patient_id,
        is_active=True
    ).first()

    return jsonify({
        "success": True,
        "has_active_qr": active_qr is not None,
        "created_at": (
            active_qr.created_at.isoformat()
            if active_qr else None
        )
    }), 200
