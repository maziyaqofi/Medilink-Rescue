from backend.crypto.hybrid_encryption import HybridEncryption

def test_medical_encryption():
    sample_data = (
        '{"conditions":[{"name":"Test condition"}],'
        '"allergies":[],"medications":[],'
        '"medical_history":[],"additional_notes":""}'
    )

    encrypted = HybridEncryption.encrypt(sample_data)

    assert encrypted["ciphertext"] != sample_data
    assert encrypted["encrypted_aes_key"]
    assert encrypted["nonce"]

    decrypted = HybridEncryption.decrypt(encrypted)

    assert decrypted == sample_data

    print("Encryption: SUCCESS")
    print("Decryption: SUCCESS")
    print("Data integrity: SUCCESS")


if __name__ == "__main__":
    test_medical_encryption()
