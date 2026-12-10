
import pytest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import rsa

from backend.crypto.aes_encryption import MedicalDataEncryption
from backend.crypto.rsa_encryption import RSAEncryption


def test_rsa_encryption():
    """
    Memastikan AES key dapat dilindungi dan dipulihkan
    menggunakan pasangan RSA public dan private key.
    """

    # Membuat pasangan RSA 2048-bit
    private_key, public_key = RSAEncryption.generate_key_pair()

    # Membuat AES key 256-bit
    aes_key = MedicalDataEncryption.generate_key()

    # Mengenkripsi AES key menggunakan RSA public key
    encrypted_key = RSAEncryption.encrypt_key(
        aes_key,
        public_key
    )

    # Memulihkan AES key menggunakan RSA private key
    decrypted_key = RSAEncryption.decrypt_key(
        encrypted_key,
        private_key
    )

    # Memastikan AES key hasil dekripsi sama dengan aslinya
    assert aes_key == decrypted_key


def test_wrong_rsa_private_key_rejected():
    """
    Memastikan AES key tidak dapat dipulihkan
    menggunakan RSA private key yang berbeda.
    """

    # Membuat pasangan RSA pertama
    private_key_1, public_key_1 = RSAEncryption.generate_key_pair()

    # Membuat pasangan RSA kedua yang berbeda
    private_key_2, _ = RSAEncryption.generate_key_pair()

    # Membuat AES key untuk pengujian
    aes_key = MedicalDataEncryption.generate_key()

    # Mengenkripsi AES key menggunakan public key pertama
    encrypted_key = RSAEncryption.encrypt_key(
        aes_key,
        public_key_1
    )

    # Mencoba membuka AES key menggunakan private key kedua
    # Proses ini seharusnya ditolak oleh RSA-OAEP
    with pytest.raises(ValueError):
        RSAEncryption.decrypt_key(
            encrypted_key,
            private_key_2
        )
