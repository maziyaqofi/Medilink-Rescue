
import base64

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization


class RSAEncryption:
    """
    Modul RSA-OAEP untuk melindungi AES encryption key.
    """

    @staticmethod
    def generate_key_pair():
        """Membuat pasangan RSA public key dan private key."""

        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        public_key = private_key.public_key()

        return private_key, public_key

    @staticmethod
    def encrypt_key(aes_key: bytes, public_key):
        """Melindungi AES key menggunakan RSA-OAEP."""

        encrypted_key = public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(
                    algorithm=hashes.SHA256()
                ),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        return base64.b64encode(encrypted_key).decode("utf-8")

    @staticmethod
    def decrypt_key(encrypted_key: str, private_key):
        """Memulihkan AES key menggunakan RSA private key."""

        encrypted_bytes = base64.b64decode(encrypted_key)

        aes_key = private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(
                    algorithm=hashes.SHA256()
                ),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        return aes_key
