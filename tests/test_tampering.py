
import pytest

from cryptography.exceptions import InvalidTag

from backend.crypto.hybrid_encryption import HybridEncryption
from backend.crypto.aes_encryption import MedicalDataEncryption


def test_hybrid_encryption_success():
    """
    Memastikan data medis dapat dienkripsi dan didekripsi
    kembali menggunakan Hybrid Encryption.
    """

    # Data pasien sintetis untuk pengujian
    plaintext = '{"patient_code": "PT-TEST-002", "blood_type": "A+"}'

    # Melakukan enkripsi menggunakan AES-256-GCM dan RSA-OAEP
    encrypted = HybridEncryption.encrypt(plaintext)

    # Mendekripsi data yang sudah dienkripsi
    decrypted = HybridEncryption.decrypt(encrypted)

    # Memastikan plaintext hasil dekripsi sama dengan data asli
    assert decrypted == plaintext


def test_tampering_detection():
    """
    Memastikan perubahan ciphertext dapat dideteksi
    oleh mekanisme autentikasi AES-256-GCM.
    """

    # Data sintetis
    plaintext = '{"patient_code": "PT-TEST-002", "blood_type": "A+"}'

    # Melakukan enkripsi
    encrypted = HybridEncryption.encrypt(plaintext)

    # Membuat salinan agar data asli tidak berubah
    tampered = encrypted.copy()

    # Mengubah karakter pertama ciphertext
    first_char = tampered["ciphertext"][0]
    replacement = "B" if first_char == "A" else "A"

    tampered["ciphertext"] = (
        replacement + tampered["ciphertext"][1:]
    )

    # AES-GCM harus menolak ciphertext yang telah dimodifikasi
    with pytest.raises(InvalidTag):
        HybridEncryption.decrypt(tampered)


def test_wrong_aes_key_rejected():
    """
    Memastikan data tidak dapat didekripsi
    menggunakan AES key yang salah.
    """

    # Data sintetis
    plaintext = '{"patient_code": "PT-TEST-003", "blood_type": "O+"}'

    # Membuat AES key asli dan AES key yang salah
    correct_key = MedicalDataEncryption.generate_key()
    wrong_key = MedicalDataEncryption.generate_key()

    # Mengenkripsi data menggunakan AES key asli
    encrypted = MedicalDataEncryption.encrypt(
        plaintext,
        correct_key
    )

    # Mencoba mendekripsi menggunakan AES key yang salah
    with pytest.raises(InvalidTag):
        MedicalDataEncryption.decrypt(
            encrypted,
            wrong_key
        )
