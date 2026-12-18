(() => {
    // Elemen halaman daftar pasien.
    const patientTableBody = document.getElementById("patientTableBody");
    const patientSearch = document.getElementById("patientSearch");
    const totalPatients = document.getElementById("totalPatients");
    const patientListMessage = document.getElementById("patientListMessage");

    let patients = [];

    // Mengambil data pasien dari backend.
    async function loadPatients() {
        try {
            const response = await fetch("/api/patients", {
                method: "GET",
                credentials: "same-origin"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Gagal mengambil data pasien."
                );
            }

            patients = data.patients || [];

            // Memperbarui total pasien.
            totalPatients.textContent = data.total;

            // Menampilkan daftar pasien.
            renderPatients(patients);

        } catch (error) {
            patientTableBody.innerHTML = `
                <tr>
                    <td colspan="5">Gagal memuat data pasien.</td>
                </tr>
            `;

            totalPatients.textContent = "0";
            patientListMessage.textContent = error.message;

            console.error("Patient list error:", error);
        }
    }

    // Menampilkan data pasien ke tabel.
    function renderPatients(patientData) {
        if (patientData.length === 0) {
            patientTableBody.innerHTML = `
                <tr>
                    <td colspan="5">Pasien tidak ditemukan.</td>
                </tr>
            `;

            patientListMessage.textContent = "Tidak ada data pasien.";
            return;
        }

        patientTableBody.innerHTML = "";

        patientData.forEach(patient => {
            const row = document.createElement("tr");

            const values = [
                patient.patient_code,
                patient.patient_name,
                patient.blood_type,
                patient.created_at
                    ? new Date(patient.created_at).toLocaleDateString("id-ID")
                    : "-",
                "Terdaftar"
            ];

            values.forEach((value, index) => {
                const cell = document.createElement("td");

                if (index === 4) {
                    const status = document.createElement("span");
                    status.className = "tag green";
                    status.textContent = value;
                    cell.appendChild(status);
                } else {
                    cell.textContent = value;
                }

                row.appendChild(cell);
            });

            patientTableBody.appendChild(row);
        });

        patientListMessage.textContent =
            `Menampilkan ${patientData.length} pasien.`;
    }

    // Pencarian berdasarkan Patient ID atau nama.
    if (patientSearch) {
        patientSearch.addEventListener("input", function () {
            const keyword = this.value.toLowerCase().trim();

            const filteredPatients = patients.filter(patient =>
                patient.patient_code.toLowerCase().includes(keyword) ||
                patient.patient_name.toLowerCase().includes(keyword)
            );

            renderPatients(filteredPatients);
        });
    }

    // Memuat ulang data setiap kali halaman dibuka.
    loadPatients();

})();
