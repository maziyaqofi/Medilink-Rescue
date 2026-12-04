
from backend.crypto.hybrid_encryption import HybridEncryption

# Data sintetis
plaintext = '{"patient_code": "PT-TEST-002", "blood_type": "A+"}'

# Enkripsi
encrypted = HybridEncryption.encrypt(plaintext)

print("ORIGINAL CIPHERTEXT:")
print(encrypted["ciphertext"][:50] + "...")

# Manipulasi ciphertext
tampered = encrypted.copy()
tampered["ciphertext"] = (
    "A" + tampered["ciphertext"][1:]
)

print("\nTESTING TAMPERED DATA...")

try:
    HybridEncryption.decrypt(tampered)
    print("WARNING: Tampered data was accepted!")

except Exception:
    print("SUCCESS: Tampered data rejected!")
