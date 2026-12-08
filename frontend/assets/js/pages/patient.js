
const medicalForm = document.getElementById("medicalForm");

if (medicalForm) {
    medicalForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const patientCode = document
            .getElementById("medicalPatientCode").value.trim();

        const patientName = document
            .getElementById("patientName").value.trim();

        const birthDate = document
            .getElementById("birthDate").value;

        const emergencyPhone = document
            .getElementById("emergencyPhone").value.trim();

        const bloodType = document
            .getElementById("bloodType").value;

        const allergies = document
            .getElementById("allergies").value.trim();

        const medicalHistory = document
            .getElementById("medicalHistory").value.trim();

        const result = document.getElementById("medicalFormResult");
        const submitButton = medicalForm.querySelector(
            'button[type="submit"]'
        );

        const payload = {
            patient_code: patientCode,
            medical_data: {
                patient_code: patientCode,
                patient_name: patientName,
                birth_date: birthDate,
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

            result.innerHTML = `
                <div class="notice">
                    <b>Data pasien berhasil disimpan!</b><br>
                    Patient ID: ${patientCode}<br>
                    Enkripsi: AES-256-GCM + RSA-OAEP
                </div>
            `;

            medicalForm.reset();

        } catch (error) {
            result.innerHTML = `
                <div class="notice">
                    <b>Penyimpanan gagal.</b><br>
                    ${error.message}
                </div>
            `;

            console.error("Patient registration error:", error);

        } finally {
            submitButton.disabled = false;
            submitButton.textContent = "Simpan Data Pasien";
        }
    });
}
