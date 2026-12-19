import hashlib
from datetime import datetime, timezone

from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError, VerifyMismatchError
from sqlalchemy.orm import validates

from backend.extensions import db

# Argon2id untuk password akun pasien.
password_hasher = PasswordHasher(type=Type.ID)

class Patient(db.Model):
    """Akun utama pasien."""

    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(254),
        unique=True,
        nullable=False,
        index=True
    )

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    profile = db.relationship(
        "PatientProfile",
        back_populates="patient",
        uselist=False,
        cascade="all, delete-orphan"
    )

    @validates("email")
    def normalize_email(self, key, value):
        if not isinstance(value, str):
            raise ValueError("Email must be a string")

        return value.strip().lower()

    @validates("username")
    def normalize_username(self, key, value):
        if not isinstance(value, str):
            raise ValueError("Username must be a string")

        return value.strip().lower()

    def set_password(self, password):
        """Membuat hash password menggunakan Argon2id."""
        if not isinstance(password, str) or not password:
            raise ValueError("Password cannot be empty")

        self.password_hash = password_hasher.hash(password)

    def verify_password(self, password):
        """Memverifikasi password tanpa menyimpan plaintext."""
        try:
            return password_hasher.verify(
                self.password_hash,
                password
            )
        except (VerifyMismatchError, VerificationError):
            return False

    def __repr__(self):
        return f"<Patient id={self.id} username={self.username}>"


class PatientProfile(db.Model):
    """Profil pribadi pasien yang disimpan terenkripsi."""

    __tablename__ = "patient_profiles"

    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    encrypted_personal_data = db.Column(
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
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    patient = db.relationship(
        "Patient",
        back_populates="profile"
    )

    def __repr__(self):
        return f"<PatientProfile patient_id={self.patient_id}>"


class PatientQRCode(db.Model):
    """QR Code unik untuk Emergency Access pasien."""

    __tablename__ = "patient_qr_codes"

    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    token_hash = db.Column(
        db.String(64),
        unique=True,
        nullable=False,
        index=True
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    revoked_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    patient = db.relationship(
        "Patient",
        backref=db.backref(
            "qr_codes",
            cascade="all, delete-orphan"
        )
    )

    @staticmethod
    def hash_token(token):
        """Menghasilkan SHA-256 hash dari token QR."""
        return hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

    def __repr__(self):
        return f"<PatientQRCode patient_id={self.patient_id}>"


class PatientMedicalInformation(db.Model):
    """Data medis pasien yang disimpan dalam bentuk terenkripsi."""

    __tablename__ = "patient_medical_information"

    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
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
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    patient = db.relationship(
        "Patient",
        backref=db.backref(
            "medical_information",
            uselist=False,
            cascade="all, delete-orphan"
        )
    )

    def __repr__(self):
        return f"<PatientMedicalInformation patient_id={self.patient_id}>"
