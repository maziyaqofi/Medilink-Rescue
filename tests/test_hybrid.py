
import json

from backend.crypto.hybrid_encryption import HybridEncryption


def test_hybrid_encryption():
    # Data pasien sintetis
    patient_data = {
        "patient_code": "PT-TEST-001",
        "blood_type": "O+",
        "allergies": ["Amoxicillin"],
        "medical_history": ["Asthma"]
    }

    plaintext = json.dumps(patient_data)

    print("\nORIGINAL MEDICAL DATA:")
    print(plaintext)

    # Enkripsi
    encrypted_package = HybridEncryption.encrypt(plaintext)

    print("\nENCRYPTION RESULT:")
    print("Algorithm:", encrypted_package["algorithm"])
    print("Ciphertext:", encrypted_package["ciphertext"][:60] + "...")
    print("Encrypted AES Key:", encrypted_package["encrypted_aes_key"][:60] + "...")

    # Dekripsi
    decrypted_data = HybridEncryption.decrypt(encrypted_package)

    print("\nDECRYPTION RESULT:")
    print(decrypted_data)

    # Validasi
    assert decrypted_data == plaintext

    print("\nHYBRID ENCRYPTION TEST: SUCCESS")
