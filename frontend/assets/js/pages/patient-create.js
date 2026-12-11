(() => {
    const medicalForm = document.getElementById("medicalForm");

    if (!medicalForm) {
        console.error("Form pendaftaran pasien tidak ditemukan.");
        return;
    }

    medicalForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        // Mengambil identitas pasien.
        const patientCode = document
            .getElementById("medicalPatientCode").value.trim();

        const patientName = document
            .getElementById("patientName").value.trim();

        const birthDate = document
            .getElementById("birthDate").value;

        // Mengambil informasi wali pasien.
        const guardianName = document
            .getElementById("guardianName").value.trim();

        const emergencyPhone = document
            .getElementById("emergencyPhone").value.trim();

        // Mengambil informasi medis.
        const bloodType = document
            .getElementById("bloodType").value;

        const allergies = document
            .getElementById("allergies").value.trim();

        const medicalHistory = document
            .getElementById("medicalHistory").value.trim();

        // Mengambil persetujuan Emergency Access.
        const consentPatientName = document
            .getElementById("consentPatientName").checked;

        const consentGuardianName = document
            .getElementById("consentGuardianName").checked;

        const consentGuardianPhone = document
            .getElementById("consentGuardianPhone").checked;

        const result = document.getElementById("medicalFormResult");

        const submitButton = medicalForm.querySelector(
            'button[type="submit"]'
        );

        // Menyusun payload untuk backend.
        const payload = {
            patient_code: patientCode,

            consent: {
                patient_name: consentPatientName,
                guardian_name: consentGuardianName,
                guardian_phone: consentGuardianPhone
            },

            medical_data: {
                patient_code: patientCode,
                patient_name: patientName,
                birth_date: birthDate,
                guardian_name: guardianName,
                emergency_phone: emergencyPhone,
                blood_type: bloodType,
                allergies: allergies,
                medical_history: medicalHistory
            }
        };

        submitButton.disabled = true;
        submitButton.textContent = "Menyimpan...";
        result.textContent = "Mengirim data ke server...";

        try {
            const response = await fetch("/api/patients", {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                if (response.status === 409) {
                    throw new Error(
                        "Patient ID sudah terdaftar. Gunakan ID lain."
                    );
                }

                throw new Error(
                    data.error || "Gagal menyimpan data pasien."
                );
            }

            // Menampilkan hasil pendaftaran.
            result.textContent =
                `Data pasien berhasil disimpan! Patient ID: ${patientCode}. ` +
                "Enkripsi: AES-256-GCM + RSA-OAEP";

            medicalForm.reset();

        } catch (error) {
            result.textContent =
                `Penyimpanan gagal. ${error.message}`;

            console.error("Patient registration error:", error);

        } finally {
            submitButton.disabled = false;
            submitButton.textContent = "Simpan Data Pasien";
        }
    });
})();
