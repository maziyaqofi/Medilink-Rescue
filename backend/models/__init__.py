
from datetime import datetime, timezone

from backend.extensions import db
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError


# Password hashing menggunakan Argon2id.
password_hasher = PasswordHasher()


class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)

    # Identitas pasien.
    patient_code = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    # Token unik untuk identitas QR Code pasien.
    qr_token = db.Column(
        db.String(64),
        unique=True,
        nullable=True
    )


    # Persetujuan untuk menampilkan informasi pada halaman Emergency Access.
    # Nilai awal False berarti informasi tidak boleh ditampilkan.
    consent_patient_name = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    consent_guardian_name = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    consent_guardian_phone = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )


    # Data medis yang disimpan dalam bentuk terenkripsi.
    encrypted_medical_data = db.Column(db.Text, nullable=False)
    encrypted_aes_key = db.Column(db.Text, nullable=False)
    nonce = db.Column(db.String(100), nullable=False)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class Staff(db.Model):
    __tablename__ = "staff"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    # Membuat password hash menggunakan Argon2id.
    def set_password(self, password):
        self.password_hash = password_hasher.hash(password)

    # Memverifikasi password yang dimasukkan Medical Staff.
    def verify_password(self, password):
        try:
            return password_hasher.verify(self.password_hash, password)
        except (VerifyMismatchError, VerificationError):
            return False
