
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


# Lokasi penyimpanan RSA keys
KEY_DIR = Path("instance/keys")
PRIVATE_KEY_PATH = KEY_DIR / "private_key.pem"
PUBLIC_KEY_PATH = KEY_DIR / "public_key.pem"


def load_or_generate_keys():
    KEY_DIR.mkdir(parents=True, exist_ok=True)

    # Jika kedua key sudah tersedia, gunakan kembali
    if PRIVATE_KEY_PATH.exists() and PUBLIC_KEY_PATH.exists():
        with open(PRIVATE_KEY_PATH, "rb") as file:
            private_key = serialization.load_pem_private_key(
                file.read(),
                password=None
            )

        with open(PUBLIC_KEY_PATH, "rb") as file:
            public_key = serialization.load_pem_public_key(
                file.read()
            )

        return private_key, public_key

    # Jangan membuat pasangan baru jika hanya satu key tersedia
    if PRIVATE_KEY_PATH.exists() or PUBLIC_KEY_PATH.exists():
        raise RuntimeError(
            "RSA key pair tidak lengkap. "
            "Periksa kembali file private dan public key."
        )

    # Generate RSA 2048-bit key pair
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    # Simpan private key
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    with open(PRIVATE_KEY_PATH, "xb") as file:
        file.write(private_bytes)

    # Batasi akses file private key
    PRIVATE_KEY_PATH.chmod(0o600)

    # Simpan public key
    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(PUBLIC_KEY_PATH, "xb") as file:
        file.write(public_bytes)

    return private_key, public_key
