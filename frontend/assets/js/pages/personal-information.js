initializePersonalInformation();
async function initializePersonalInformation() {
    const form = document.getElementById("personal-information-form");
    const message = document.getElementById("profile-message");
    const actions = form?.querySelector(".actions");

    if (!form || !message || !actions) return;

    const fields = {
        full_name: document.getElementById("full-name"),
        date_of_birth: document.getElementById("date-of-birth"),
        gender: document.getElementById("gender"),
        phone: document.getElementById("phone"),
        address: document.getElementById("address")
    };

    let originalData = {};
    let hasProfile = false;
    let isEditing = false;

    function getFormData() {
        return Object.fromEntries(
            Object.entries(fields).map(([key, field]) => [
                key,
                field.value.trim()
            ])
        );
    }

    function fillForm(data = {}) {
        Object.entries(fields).forEach(([key, field]) => {
            field.value = data[key] || "";
        });
    }

    function setFieldsDisabled(disabled) {
        Object.values(fields).forEach(field => {
            field.disabled = disabled;
        });
    }

    function showMessage(text, type = "info") {
        message.textContent = text;
        message.style.color =
            type === "error" ? "#dc2626" :
            type === "success" ? "#16845b" :
            "#6b7b8d";
    }

    function renderActions(mode) {
        actions.innerHTML = "";

        if (mode === "view") {
            const editButton = document.createElement("button");
            editButton.type = "button";
            editButton.className = "btn primary";
            editButton.textContent = "Edit";
            editButton.addEventListener("click", startEditing);

            actions.appendChild(editButton);
            return;
        }

        const saveButton = document.createElement("button");
        saveButton.type = "submit";
        saveButton.className = "btn primary";
        saveButton.id = "save-profile-button";
        saveButton.textContent = "Save Changes";

        actions.appendChild(saveButton);

        if (mode === "edit") {
            const cancelButton = document.createElement("button");
            cancelButton.type = "button";
            cancelButton.className = "btn outline";
            cancelButton.textContent = "Cancel";
            cancelButton.addEventListener("click", cancelEditing);

            actions.insertBefore(cancelButton, saveButton);
        }
    }

    function startEditing() {
        originalData = getFormData();
        isEditing = true;

        setFieldsDisabled(false);
        renderActions("edit");
        showMessage("");
    }

    function cancelEditing() {
        fillForm(originalData);
        isEditing = false;

        setFieldsDisabled(true);
        renderActions("view");
        showMessage("Changes discarded.");
    }

    async function getCSRFToken() {
        const response = await fetch("/api/csrf-token", {
            credentials: "same-origin"
        });

        if (!response.ok) {
            throw new Error("Unable to obtain security token.");
        }

        const data = await response.json();
        return data.csrf_token;
    }

    async function loadProfile() {
        try {
            showMessage("Loading personal information...");

            const response = await fetch("/api/patient-profile", {
                method: "GET",
                credentials: "same-origin"
            });

            if (response.status === 401) {
                throw new Error("Your session has expired. Please log in again.");
            }

            if (!response.ok) {
                throw new Error("Unable to load personal information.");
            }

            const data = await response.json();
            const profile = data.profile || null;

            if (profile && Object.values(profile).some(
                value => value !== null && value !== ""
            )) {
                hasProfile = true;
                fillForm(profile);
                originalData = getFormData();

                setFieldsDisabled(true);
                renderActions("view");
                showMessage("");
            } else {
                hasProfile = false;
                isEditing = true;

                fillForm({});
                setFieldsDisabled(false);
                renderActions("new");
                showMessage("Please complete your personal information.");
            }

        } catch (error) {
            console.error("Profile loading error:", error);
            showMessage(error.message, "error");
        }
    }

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        if (hasProfile && !isEditing) return;

        if (!form.reportValidity()) return;

        const saveButton = document.getElementById("save-profile-button");
        if (saveButton) saveButton.disabled = true;

        try {
            showMessage("Saving personal information...");

            const csrfToken = await getCSRFToken();

            const response = await fetch("/api/patient-profile", {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                credentials: "same-origin",
                body: JSON.stringify({
                    profile: getFormData()
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || data.message || "Failed to save profile."
                );
            }

            hasProfile = true;
            isEditing = false;

            fillForm(data.profile || getFormData());
            originalData = getFormData();

            setFieldsDisabled(true);
            renderActions("view");
            showMessage("Personal information saved successfully.", "success");

        } catch (error) {
            console.error("Profile save error:", error);
            showMessage(error.message, "error");

            if (saveButton) saveButton.disabled = false;
        }
    });

    await loadProfile();
}
