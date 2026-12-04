from datetime import datetime, timezone

from backend.extensions import db


class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)

    patient_code = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    encrypted_medical_data = db.Column(
        db.Text,
        nullable=False
    )

    encrypted_aes_key = db.Column(
        db.Text,
        nullable=False
    )

    nonce = db.Column(
        db.String(100),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )