
from backend.crypto.aes_encryption import MedicalDataEncryption
from backend.crypto.rsa_encryption import RSAEncryption

# 1. Generate pasangan RSA
private_key, public_key = RSAEncryption.generate_key_pair()

# 2. Generate AES key
aes_key = MedicalDataEncryption.generate_key()

# 3. Enkripsi AES key menggunakan RSA public key
encrypted_key = RSAEncryption.encrypt_key(
    aes_key,
    public_key
)

print("=== RSA ENCRYPTED AES KEY ===")
print(encrypted_key)

# 4. Dekripsi AES key menggunakan RSA private key
decrypted_key = RSAEncryption.decrypt_key(
    encrypted_key,
    private_key
)

# 5. Verifikasi
assert aes_key == decrypted_key

print("\nAES KEY BERHASIL DIPULIHKAN")
print("RSA-OAEP TEST: SUCCESS")
