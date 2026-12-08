
from backend.crypto.aes_encryption import MedicalDataEncryption
from backend.crypto.rsa_encryption import RSAEncryption


def test_rsa_encryption():
    # Generate pasangan RSA
    private_key, public_key = RSAEncryption.generate_key_pair()

    # Generate AES key
    aes_key = MedicalDataEncryption.generate_key()

    # Enkripsi AES key menggunakan RSA public key
    encrypted_key = RSAEncryption.encrypt_key(
        aes_key,
        public_key
    )

    print("\n=== RSA ENCRYPTED AES KEY ===")
    print(encrypted_key)

    # Dekripsi AES key menggunakan RSA private key
    decrypted_key = RSAEncryption.decrypt_key(
        encrypted_key,
        private_key
    )

    # Verifikasi
    assert aes_key == decrypted_key

    print("\nAES KEY BERHASIL DIPULIHKAN")
    print("RSA-OAEP TEST: SUCCESS")
