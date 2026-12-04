
from backend.crypto.aes_encryption import MedicalDataEncryption
from backend.crypto.rsa_encryption import RSAEncryption
from backend.crypto.key_manager import load_or_generate_keys


class HybridEncryption:

    @staticmethod
    def encrypt(medical_data: str) -> dict:
        # Ambil RSA public key permanen
        _, public_key = load_or_generate_keys()

        # Generate AES key baru untuk setiap data
        aes_key = MedicalDataEncryption.generate_key()

        # Enkripsi data medis dengan AES-256-GCM
        encrypted_data = MedicalDataEncryption.encrypt(
            medical_data,
            aes_key
        )

        # Lindungi AES key menggunakan RSA-OAEP
        encrypted_aes_key = RSAEncryption.encrypt_key(
            aes_key,
            public_key
        )

        return {
            "algorithm": "AES-256-GCM + RSA-OAEP",
            "nonce": encrypted_data["nonce"],
            "ciphertext": encrypted_data["ciphertext"],
            "encrypted_aes_key": encrypted_aes_key
        }

    @staticmethod
    def decrypt(encrypted_package: dict) -> str:
        # Ambil RSA private key permanen
        private_key, _ = load_or_generate_keys()

        # Pulihkan AES key
        aes_key = RSAEncryption.decrypt_key(
            encrypted_package["encrypted_aes_key"],
            private_key
        )

        # Siapkan data terenkripsi
        encrypted_data = {
            "nonce": encrypted_package["nonce"],
            "ciphertext": encrypted_package["ciphertext"]
        }

        # Dekripsi data medis
        return MedicalDataEncryption.decrypt(
            encrypted_data,
            aes_key
        )
