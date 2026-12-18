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