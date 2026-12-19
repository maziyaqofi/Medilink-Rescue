function initializePrivacyConsent() {
    const consentFields = {
        name: document.getElementById("consent-name"),
        age: document.getElementById("consent-age"),
        blood: document.getElementById("consent-blood"),
        allergies: document.getElementById("consent-allergies"),
        conditions: document.getElementById("consent-conditions"),
        contacts: document.getElementById("consent-contacts")
    };

    const saveButton = document.getElementById("save-consent");
    const message = document.getElementById("consent-message");

    const STORAGE_KEY = "medilink_consent_preferences";

    if (!saveButton || !message) {
        console.error("Privacy Consent elements not found.");
        return;
    }

    // Load saved preferences
    function loadPreferences() {
        const savedData = localStorage.getItem(STORAGE_KEY);

        if (!savedData) return;

        try {
            const preferences = JSON.parse(savedData);

            Object.entries(consentFields).forEach(([key, input]) => {
                if (input) {
                    input.checked = preferences[key] === true;
                }
            });

            message.textContent = "Your preferences have been loaded.";
        } catch (error) {
            console.error("Failed to load consent preferences:", error);
            message.textContent = "Unable to load saved preferences.";
        }
    }

    // Save preferences
    function savePreferences() {
        const preferences = {};

        Object.entries(consentFields).forEach(([key, input]) => {
            preferences[key] = input ? input.checked : false;
        });

        try {
            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(preferences)
            );

            message.textContent = "Your preferences have been saved successfully.";
            message.style.color = "#16766e";

        } catch (error) {
            console.error("Failed to save preferences:", error);

            message.textContent = "Failed to save preferences. Please try again.";
            message.style.color = "#dc2626";
        }
    }

    // Save button event
    saveButton.addEventListener("click", savePreferences);

    loadPreferences();
}

initializePrivacyConsent();
