
from backend.crypto.key_manager import load_or_generate_keys

private_key, public_key = load_or_generate_keys()

print("RSA KEY MANAGER TEST")
print("--------------------")
print("Private key loaded:", private_key is not None)
print("Public key loaded:", public_key is not None)
print("Key size:", private_key.key_size)
print("RSA key pair ready!")
