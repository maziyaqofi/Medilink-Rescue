
import os
import base64

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class MedicalDataEncryption:
    """
    Modul enkripsi data medis menggunakan AES-256-GCM.
    """

    @staticmethod
    def generate_key():
        """Membuat kunci AES 256-bit (32 bytes)."""
        return AESGCM.generate_key(bit_length=256)

    @staticmethod
    def encrypt(plaintext: str, key: bytes) -> dict:
        """Mengenkripsi data medis."""
        aesgcm = AESGCM(key)

        # Nonce 12 bytes dan unik untuk setiap enkripsi
        nonce = os.urandom(12)

        ciphertext = aesgcm.encrypt(
            nonce,
            plaintext.encode("utf-8"),
            None
        )

        return {
            "nonce": base64.b64encode(nonce).decode("utf-8"),
            "ciphertext": base64.b64encode(ciphertext).decode("utf-8")
        }

    @staticmethod
    def decrypt(encrypted_data: dict, key: bytes) -> str:
        """Mendekripsi data medis."""
        aesgcm = AESGCM(key)

        nonce = base64.b64decode(encrypted_data["nonce"])
        ciphertext = base64.b64decode(encrypted_data["ciphertext"])

        plaintext = aesgcm.decrypt(
            nonce,
            ciphertext,
            None
        )

        return plaintext.decode("utf-8")
