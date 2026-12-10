
# Medilink Rescue

**Personal Medical Information & Emergency Access System**

Medilink Rescue is a web-based medical information management system designed to help authorized medical staff securely manage patient medical information.

The application implements hybrid encryption to protect sensitive medical data stored in a PostgreSQL database.

## Features

- Medical Staff authentication.
- Password hashing using Argon2id.
- Patient medical data registration.
- Encrypted medical data storage.
- Hybrid encryption using AES-256-GCM and RSA-OAEP.
- Authenticated patient data retrieval and decryption.
- Input validation and duplicate patient ID detection.
- Automated cryptography tests.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | PostgreSQL |
| ORM | Flask-SQLAlchemy |
| Symmetric Encryption | AES-256-GCM |
| Asymmetric Encryption | RSA-OAEP |
| Password Hashing | Argon2id |
| Testing | Pytest |

## Cryptography Implementation

### 1. AES-256-GCM
Used to encrypt patient medical information.

- 256-bit AES key.
- 12-byte random nonce.
- Authenticated encryption with integrity verification.

### 2. RSA-OAEP
Used to encrypt (wrap) the AES key.

- RSA 2048-bit key pair.
- OAEP padding.
- SHA-256.

### 3. Hybrid Encryption
Each patient record is encrypted using a generated AES key. The AES key is then protected using the RSA public key.

The database stores:
- Encrypted medical data (ciphertext).
- Encrypted AES key.
- Nonce.

### 4. Argon2id
Used to hash Medical Staff passwords before storing them in the database.

## Project Structure

```text
Medilink-Rescue/
├── backend/
│   ├── crypto/
│   ├── models/
│   ├── routes/
│   ├── app.py
│   ├── config.py
│   └── extensions.py
├── frontend/
│   ├── assets/
│   │   ├── css/
│   │   └── js/
│   ├── components/
│   ├── pages/
│   └── index.html
├── instance/
│   └── keys/
├── scripts/
├── tests/
├── .env
├── .gitignore
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.12
- PostgreSQL 16
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/maziyaqofi/Medilink-Rescue.git
cd Medilink-Rescue
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create PostgreSQL Database

Create a PostgreSQL database named:

```sql
CREATE DATABASE medilink_rescue;
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://YOUR_DB_USER:YOUR_DB_PASSWORD@localhost:5432/medilink_rescue
SECRET_KEY=YOUR_RANDOM_SECRET_KEY
```

Replace the placeholder values with your local configuration.

Never commit `.env` to Git.

### 6. Create Medical Staff Account

```bash
python scripts/create_staff.py
```

Follow the terminal prompts to create a Medical Staff account.

### 7. Run the Application

```bash
python -m backend.app
```

Open the application at:

http://127.0.0.1:5001/

## Running Tests

Run the automated cryptography test suite:

```bash
PYTHONPATH=. python -m pytest tests/ -v
```

The test suite covers:

- AES encryption and decryption.
- Hybrid encryption.
- RSA encryption and decryption.
- Key management.
- Ciphertext tampering detection.
- Rejection of an incorrect AES key.
- Rejection of an incorrect RSA private key.

## Security Notes and Limitations

- Medical data is encrypted before being stored in the database.
- Medical Staff passwords are hashed using Argon2id.
- Patient data API endpoints require authentication.
- RSA private keys must be protected and must never be committed to the repository.
- The current application is an academic prototype and is not yet ready for production deployment.
- HTTPS, production-grade key management, session revocation, and additional security hardening are required before real-world deployment.
- Use synthetic patient data for testing and demonstration.

## Project Status

Developed as an academic project for the Cryptography course.

**Medilink Rescue — Secure Medical Information Access.**
