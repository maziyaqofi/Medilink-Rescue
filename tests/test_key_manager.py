
from backend.crypto.key_manager import load_or_generate_keys


def test_key_manager():
    private_key, public_key = load_or_generate_keys()

    print("\n=== RSA KEY MANAGER TEST ===")
    print("Private key loaded:", private_key is not None)
    print("Public key loaded:", public_key is not None)

    # Validasi pasangan kunci
    assert private_key is not None
    assert public_key is not None
    assert private_key.key_size == 2048
    assert public_key.key_size == 2048

    print("Key size:", private_key.key_size)
    print("RSA key pair ready!")
