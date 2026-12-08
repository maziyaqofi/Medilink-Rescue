
from backend.crypto.aes_encryption import MedicalDataEncryption


def test_aes_encryption():
    # Data pasien sintetis
    medical_data = """
    {
        "patient_id": "PT-TEST-001",
        "blood_type": "O+",
        "allergy": "Amoxicillin",
        "medical_history": "Asthma"
    }
    """

    # Generate AES-256 key
    key = MedicalDataEncryption.generate_key()

    # Encryption
    encrypted = MedicalDataEncryption.encrypt(
        medical_data,
        key
    )

    print("\n=== DATA ASLI ===")
    print(medical_data)

    print("\n=== DATA TERENKRIPSI ===")
    print(encrypted["ciphertext"])

    # Decryption
    decrypted = MedicalDataEncryption.decrypt(
        encrypted,
        key
    )

    print("\n=== HASIL DEKRIPSI ===")
    print(decrypted)

    # Verification
    assert decrypted == medical_data

    print("\nAES-256-GCM TEST: SUCCESS")
