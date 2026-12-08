
const staffAccessForm = document.getElementById("staffAccessForm");

if (staffAccessForm) {
    staffAccessForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const patientCode = document
            .getElementById("staffPatientCode")
            .value.trim();

        const result = document.getElementById("staffResult");
        const button = document.getElementById("staffAccessButton");

        button.disabled = true;
        button.textContent = "Mencari data...";
        result.textContent = "Mengambil informasi pasien...";

        try {
            const response = await fetch(
                `/api/patients/${encodeURIComponent(patientCode)}`
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Data pasien tidak ditemukan."
                );
            }

            const medical = data.medical_data;

            result.replaceChildren();

            const heading = document.createElement("h3");
            heading.textContent = "Informasi Medis Pasien";

            const notice = document.createElement("p");
            notice.className = "tiny muted";
            notice.textContent =
                "Data berhasil diambil dan didekripsi oleh backend.";

            const table = document.createElement("table");
            table.className = "table";

            const fields = [
                ["Patient ID", medical.patient_code],
                ["Nama Pasien", medical.patient_name],
                ["Tanggal Lahir", medical.birth_date],
                ["Kontak Darurat", medical.emergency_phone],
                ["Golongan Darah", medical.blood_type],
                ["Alergi Obat", medical.allergies],
                ["Riwayat Penyakit", medical.medical_history]
            ];

            const tbody = document.createElement("tbody");

            fields.forEach(([label, value]) => {
                const row = document.createElement("tr");

                const header = document.createElement("th");
                header.textContent = label;

                const cell = document.createElement("td");
                cell.textContent = value || "-";

                row.append(header, cell);
                tbody.appendChild(row);
            });

            table.appendChild(tbody);

            const status = document.createElement("div");
            status.className = "notice";
            status.textContent =
                "Data medis berhasil didekripsi menggunakan AES-256-GCM dan RSA-OAEP.";

            result.append(heading, notice, table, status);

        } catch (error) {
            result.replaceChildren();

            const message = document.createElement("div");
            message.className = "notice";
            message.textContent = error.message;

            result.appendChild(message);

            console.error("Medical staff access error:", error);

        } finally {
            button.disabled = false;
            button.textContent = "Cari Data Pasien";
        }
    });
}
