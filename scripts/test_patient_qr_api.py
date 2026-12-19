import getpass
import requests

BASE_URL = "http://127.0.0.1:5001"

session = requests.Session()


def get_csrf_token():
    response = session.get(f"{BASE_URL}/api/csrf-token")
    response.raise_for_status()
    return response.json()["csrf_token"]


def login():
    print("=== LOGIN PATIENT ===")

    identifier = input("Email atau username: ")
    password = getpass.getpass("Password: ")

    csrf_token = get_csrf_token()

    response = session.post(
        f"{BASE_URL}/api/patient-auth/login",
        json={
            "identifier": identifier,
            "password": password
        },
        headers={
            "X-CSRFToken": csrf_token
        }
    )

    print("Login status:", response.status_code)
    print("Response:", response.json())

    return response.status_code == 200


def test_qr_api():
    csrf_token = get_csrf_token()

    print("\n=== 1. GENERATE QR ===")

    csrf_token = get_csrf_token()

    response = session.post(
        f"{BASE_URL}/api/patient-qr/generate",
        json={},
        headers={
            "X-CSRFToken": csrf_token
        }
    )

    print("Status:", response.status_code)

    if response.status_code != 201:
        print("Response:", response.text)
        return

    data = response.json()

    print("Success:", data["success"])
    print("QR URL:", data["qr_url"])
    print("Created at:", data["created_at"])

    # Simpan gambar QR untuk pemeriksaan.
    import base64

    qr_image_data = data["qr_image"].split(",", 1)[1]

    with open("qr_test.png", "wb") as file:
        file.write(base64.b64decode(qr_image_data))

    print("QR image berhasil disimpan: qr_test.png")

    print("\n=== 2. CHECK QR STATUS ===")

    response = session.get(
        f"{BASE_URL}/api/patient-qr/status"
    )

    print("Status:", response.status_code)
    print("Response:", response.json())

    print("\n=== 3. REVOKE QR ===")

    csrf_token = get_csrf_token()

    response = session.post(
        f"{BASE_URL}/api/patient-qr/revoke",
        json={},
        headers={
            "X-CSRFToken": csrf_token
        }
    )

    print("Status:", response.status_code)
    print("Response:", response.json())

    print("\n=== 4. CHECK STATUS AFTER REVOKE ===")

    response = session.get(
        f"{BASE_URL}/api/patient-qr/status"
    )

    print("Status:", response.status_code)
    print("Response:", response.json())


if __name__ == "__main__":
    if login():
        test_qr_api()
    else:
        print("Login gagal. Pengujian dihentikan.")
