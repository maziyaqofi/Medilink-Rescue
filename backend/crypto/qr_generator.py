
import secrets
import qrcode
from io import BytesIO


def generate_qr_token():
    """
    Membuat token acak yang aman untuk identitas QR pasien.
    Token tidak memuat patient_code atau informasi medis.
    """
    return secrets.token_urlsafe(32)


def generate_qr_image(url):
    """
    Membuat gambar QR Code dari URL halaman emergency.
    QR Code hanya menyimpan URL, bukan data medis pasien.
    """

    # Membuat QR Code
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )

    qr.add_data(url)
    qr.make(fit=True)

    # Menghasilkan gambar QR Code
    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    # Menyimpan gambar ke memory tanpa membuat file sementara
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)

    return buffer
