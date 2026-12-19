(() => {
    const emailElement = document.getElementById("account-email");
    const usernameElement = document.getElementById("account-username");
    const patientIdElement = document.getElementById("account-patient-id");

    const passwordForm = document.getElementById("change-password-form");
    const passwordMessage = document.getElementById("password-message");
    const deleteAccountButton = document.getElementById("delete-account-button");

    // Load account information.
    async function loadAccountInformation() {
        try {
            const response = await fetch("/api/patient-auth/me", {
                credentials: "same-origin",
                cache: "no-store"
            });

            if (!response.ok) {
                throw new Error("Unable to retrieve account information.");
            }

            const data = await response.json();
            const patient = data.patient;

            if (!patient) {
                throw new Error("Patient information not found.");
            }

            emailElement.textContent = patient.email || "-";
            usernameElement.textContent = patient.username || "-";
            patientIdElement.textContent = patient.id || "-";

        } catch (error) {
            console.error("Account information error:", error);

            emailElement.textContent = "Unavailable";
            usernameElement.textContent = "Unavailable";
            patientIdElement.textContent = "Unavailable";
        }
    }

    // Password change is not connected to the backend yet.
    if (passwordForm) {
        passwordForm.addEventListener("submit", function (event) {
            event.preventDefault();

            passwordMessage.textContent =
                "Password change is not available yet.";

            passwordMessage.style.color = "#c63d3d";
        });
    }

    // Account deletion is not connected to the backend yet.
    if (deleteAccountButton) {
        deleteAccountButton.addEventListener("click", function () {
            alert(
                "Account deletion is not available yet."
            );
        });
    }

    // Initialize page.
    loadAccountInformation();
})();
