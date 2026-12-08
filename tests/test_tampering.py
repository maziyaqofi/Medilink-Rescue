
import pytest

from backend.crypto.hybrid_encryption import HybridEncryption


def test_tampering_detection():
    # Data sintetis
    plaintext = '{"patient_code": "PT-TEST-002", "blood_type": "A+"}'

    # Enkripsi
    encrypted = HybridEncryption.encrypt(plaintext)

    print("\n=== ORIGINAL CIPHERTEXT ===")
    print(encrypted["ciphertext"][:50] + "...")

    # Manipulasi ciphertext
    tampered = encrypted.copy()

    first_char = tampered["ciphertext"][0]
    replacement = "B" if first_char == "A" else "A"

    tampered["ciphertext"] = (
        replacement + tampered["ciphertext"][1:]
    )

    print("\n=== TESTING TAMPERED DATA ===")

    # Data yang telah dimanipulasi harus ditolak
    with pytest.raises(Exception):
        HybridEncryption.decrypt(tampered)

    print("SUCCESS: Tampered data rejected!")
