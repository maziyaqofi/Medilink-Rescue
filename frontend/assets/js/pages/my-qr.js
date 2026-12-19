(() => {
    const preview = document.getElementById("qr-preview");
    const patientIdElement = document.getElementById("qr-patient-id");
    const generateButton = document.getElementById("generate-qr");
    const downloadButton = document.getElementById("download-qr");

    if (!preview || !generateButton || !downloadButton) {
        console.error("My QR page elements not found.");
        return;
    }

    let currentQRImage = null;

    // Display the generated QR image.
    function displayQRCode(imageData) {
        preview.innerHTML = "";

        const image = document.createElement("img");
        image.src = imageData;
        image.alt = "Patient Emergency QR Code";
        image.className = "qr-generated-image";

        preview.appendChild(image);

        const description = document.createElement("small");
        description.textContent = "Your Emergency QR Code is ready.";
        preview.appendChild(description);

        currentQRImage = imageData;
        downloadButton.disabled = false;
    }

    // Display an empty QR placeholder.
    function displayPlaceholder(message) {
        preview.innerHTML = `
            <span class="qr-placeholder-icon">▦</span>
            <p>QR Code will appear here</p>
            <small>${message}</small>
        `;

        currentQRImage = null;
        downloadButton.disabled = true;
    }

    // Load authenticated patient information.
    async function loadPatientInfo() {
        try {
            const response = await fetch("/api/patient-auth/me", {
                credentials: "same-origin"
            });

            if (!response.ok) {
                throw new Error("Unable to load patient information.");
            }

            const data = await response.json();
            const patient = data.patient;

            if (patient?.id) {
                patientIdElement.textContent = patient.id;
            } else {
                patientIdElement.textContent = "-";
            }

        } catch (error) {
            console.error("Patient information error:", error);
            patientIdElement.textContent = "-";
        }
    }

    // Check whether the patient already has an active QR.
    async function checkQRStatus() {
        try {
            const response = await fetch("/api/patient-qr/status", {
                credentials: "same-origin",
                cache: "no-store"
            });

            if (!response.ok) {
                throw new Error("Unable to check QR status.");
            }

            const data = await response.json();

            if (data.has_active_qr) {
                displayPlaceholder(
                    "An active QR Code exists. Generate a new one to display it here."
                );
            } else {
                displayPlaceholder(
                    "Your QR Code has not been generated yet."
                );
            }

        } catch (error) {
            console.error("QR status error:", error);

            displayPlaceholder(
                "Unable to check QR Code status. Please try again."
            );
        }
    }

    // Generate a new QR Code.
    async function generateQRCode() {
        generateButton.disabled = true;
        generateButton.textContent = "Generating...";

        try {
            const csrfToken = await getCSRFToken();

            const response = await fetch("/api/patient-qr/generate", {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrfToken
                },
                credentials: "same-origin"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Failed to generate QR Code."
                );
            }

            displayQRCode(data.qr_image);

            alert("Your Emergency QR Code has been generated.");

        } catch (error) {
            console.error("QR generation error:", error);

            alert(error.message || "Unable to generate QR Code.");

        } finally {
            generateButton.disabled = false;
            generateButton.textContent = "Generate QR Code";
        }
    }

    // Download the QR Code as PNG.
    function downloadQRCode() {
        if (!currentQRImage) {
            alert("Please generate your QR Code first.");
            return;
        }

        const link = document.createElement("a");
        link.href = currentQRImage;
        link.download = "medilink-emergency-qr.png";

        document.body.appendChild(link);
        link.click();
        link.remove();
    }

    // Event listeners.
    generateButton.addEventListener("click", generateQRCode);
    downloadButton.addEventListener("click", downloadQRCode);

    // Initialize page.
    loadPatientInfo();
    checkQRStatus();
})();
