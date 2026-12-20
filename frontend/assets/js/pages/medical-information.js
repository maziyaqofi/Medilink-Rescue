initializeMedicalInformation();

async function initializeMedicalInformation() {
    const form = document.getElementById("medical-information-form");
    const message = document.getElementById("medical-message");
    const notesField = document.getElementById("medical-notes");
    const saveButton = document.getElementById("save-medical-button");

    if (!form || !message || !notesField || !saveButton) return;

    // Prevent duplicate initialization.
    if (form.dataset.initialized === "true") return;
    form.dataset.initialized = "true";

    const API_URL = "/api/patient-medical-information";

    const categories = {
        condition: {
            key: "conditions",
            listId: "conditions-list",
            title: "Medical Condition",
            fields: [
                { name: "name", label: "Condition Name", required: true },
                { name: "notes", label: "Notes", type: "textarea" }
            ]
        },
        allergy: {
            key: "allergies",
            listId: "allergies-list",
            title: "Allergy",
            fields: [
                { name: "allergen", label: "Allergen", required: true },
                { name: "reaction", label: "Reaction" },
                { name: "severity", label: "Severity" }
            ]
        },
        medication: {
            key: "medications",
            listId: "medications-list",
            title: "Medication",
            fields: [
                { name: "name", label: "Medication Name", required: true },
                { name: "dosage", label: "Dosage" },
                { name: "frequency", label: "Frequency" }
            ]
        },
        history: {
            key: "medical_history",
            listId: "history-list",
            title: "Medical History",
            fields: [
                { name: "title", label: "Title", required: true },
                { name: "date", label: "Date", type: "date" },
                { name: "description", label: "Description", type: "textarea" }
            ]
        }
    };

    let medicalData = {
        conditions: [],
        allergies: [],
        medications: [],
        medical_history: [],
        additional_notes: ""
    };

    let isSaving = false;

    // --------------------------------------------------
    // CSRF
    // --------------------------------------------------

    async function getCSRFToken() {
        const response = await fetch("/api/csrf-token", {
            method: "GET",
            credentials: "same-origin",
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Unable to obtain security token.");
        }

        const data = await response.json();
        return data.csrf_token;
    }

    // --------------------------------------------------
    // MESSAGE
    // --------------------------------------------------

    function showMessage(text, type = "info") {
        message.textContent = text;

        message.style.color =
            type === "error" ? "#dc2626" :
            type === "success" ? "#16845b" :
            "#6b7b8d";
    }

    // --------------------------------------------------
    // SAFE ELEMENT CREATION
    // --------------------------------------------------

    function createElement(tag, className, text) {
        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;
    }

    
    // --------------------------------------------------
    // RENDER MEDICAL ITEMS
    // --------------------------------------------------

    function renderItems(categoryName) {
        const category = categories[categoryName];
        const container = document.getElementById(category.listId);

        if (!container) return;

        container.replaceChildren();

        const items = medicalData[category.key];

        if (items.length === 0) {
            const empty = createElement(
                "div",
                "medical-empty",
                `No ${category.title.toLowerCase()} records added yet.`
            );

            container.appendChild(empty);
            return;
        }

        items.forEach((item, index) => {
            const card = createElement("div", "medical-item");
            const details = createElement("div", "medical-item-details");
            const actions = createElement("div", "medical-item-actions");

            // Card layout
            card.style.cssText = `
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 20px;
                padding: 10px 20px;
                margin-bottom: 12px;
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                box-sizing: border-box;
            `;

            // Information layout
            details.style.cssText = `
                flex: 1;
                min-width: 0;
            `;

            category.fields.forEach(field => {
                const value = item[field.name];

                if (!value) return;

                const detail = createElement(
                    "p",
                    "medical-item-detail"
                );

                detail.style.cssText = `
                    margin: 4px 0;
                    font-size: 14px;
                    line-height: 1.6;
                    color: #334155;
                    overflow-wrap: anywhere;
                `;

                const label = createElement(
                    "strong",
                    "",
                    `${field.label}: `
                );

                const text = createElement("span", "", value);

                detail.append(label, text);
                details.appendChild(detail);
            });

            // Action buttons layout
            actions.style.cssText = `
                display: flex;
                align-items: center;
                justify-content: flex-end;
                gap: 8px;
                flex-shrink: 0;
            `;

            // Edit button
            const editButton = createElement(
                "button",
                "btn-edit-item",
                "Edit"
            );

            editButton.type = "button";

            editButton.style.cssText = `
                padding: 4px 10px;
                border: 1px solid #397889;
                border-radius: 7px;
                background: #ffffff;
                color: #397889;
                font-size: 13px;
                font-weight: 600;
                cursor: pointer;
            `;

            editButton.addEventListener("click", () => {
                openItemForm(categoryName, index);
            });

            // Delete button
            const deleteButton = createElement(
                "button",
                "btn-delete-item",
                "Delete"
            );

            deleteButton.type = "button";

            deleteButton.style.cssText = `
                padding: 4px 10px;
                border: 1px solid #dc2626;
                border-radius: 7px;
                background: #ffffff;
                color: #dc2626;
                font-size: 13px;
                font-weight: 600;
                cursor: pointer;
            `;

            deleteButton.addEventListener("click", () => {
                deleteItem(categoryName, index);
            });

            // Append elements
            actions.append(editButton, deleteButton);
            card.append(details, actions);

            container.appendChild(card);
        });
    }


    function renderAllItems() {
        Object.keys(categories).forEach(renderItems);
    }

    // --------------------------------------------------
    // ITEM FORM MODAL
    // --------------------------------------------------

    function openItemForm(categoryName, itemIndex = null) {
        const category = categories[categoryName];

        if (!category) return;

        const isEditing = itemIndex !== null;
        const existingItem = isEditing
            ? medicalData[category.key][itemIndex]
            : {};

        const overlay = createElement("div", "medical-modal-overlay");
        const modal = createElement("div", "medical-modal");

        overlay.style.cssText = `
            position: fixed;
            inset: 0;
            z-index: 9999;
            background: rgba(15, 23, 42, 0.55);
            backdrop-filter: blur(3px);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            overflow-y: auto;
        `;

        modal.style.cssText = `
            background: #ffffff;
            width: 100%;
            max-width: 500px;
            max-height: 90vh;
            overflow-y: auto;
            padding: 32px;
            border-radius: 16px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.18);
            box-sizing: border-box;
        `;

        const modalTitle = createElement(
            "h3",
            "",
            `${isEditing ? "Edit" : "Add"} ${category.title}`
        );

        modalTitle.style.cssText = `
            margin: 0 0 24px;
            color: #183b56;
            font-size: 20px;
            font-weight: 700;
        `;

        const itemForm = document.createElement("form");

        itemForm.noValidate = false;

        category.fields.forEach(field => {
            const group = createElement("div", "form-group");

            group.style.cssText = `
                display: flex;
                flex-direction: column;
                gap: 8px;
                margin-bottom: 20px;
                width: 100%;
            `;

            const label = createElement(
                "label",
                "",
                field.label
            );

            label.htmlFor = `medical-field-${field.name}`;

            label.style.cssText = `
                display: block;
                font-size: 14px;
                font-weight: 600;
                color: #334155;
                margin: 0;
            `;

            let input;

            if (field.type === "textarea") {
                input = document.createElement("textarea");
                input.rows = 3;
                input.maxLength = 1000;
            } else {
                input = document.createElement("input");
                input.type = field.type || "text";
                input.maxLength = 1000;
            }

            input.id = `medical-field-${field.name}`;
            input.name = field.name;
            input.value = existingItem[field.name] || "";
            input.required = Boolean(field.required);

            input.style.cssText = `
                display: block;
                width: 100%;
                min-height: ${field.type === "textarea" ? "110px" : "44px"};
                padding: 11px 13px;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                background: #ffffff;
                color: #1e293b;
                font-size: 14px;
                font-family: inherit;
                box-sizing: border-box;
                outline: none;
                resize: vertical;
            `;

            group.append(label, input);
            itemForm.appendChild(group);
        });

        const actions = createElement("div", "form-actions");

        actions.style.cssText = `
            display: flex;
            justify-content: flex-end;
            align-items: center;
            gap: 10px;
            margin-top: 28px;
        `;

        const cancelButton = createElement(
            "button",
            "btn outline",
            "Cancel"
        );

        cancelButton.type = "button";

        cancelButton.style.cssText = `
            padding: 10px 18px;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            background: #ffffff;
            color: #334155;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
        `;

        const submitButton = createElement(
            "button",
            "btn-primary",
            isEditing ? "Update" : "Add"
        );

        submitButton.type = "submit";

        submitButton.style.cssText = `
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            background: #397889;
            color: #ffffff;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
        `;

        actions.append(cancelButton, submitButton);

        // Place action buttons inside the form
        itemForm.appendChild(actions);

        modal.append(modalTitle, itemForm);
        overlay.appendChild(modal);

        document.body.appendChild(overlay);

        function closeModal() {
            overlay.remove();
        }

        cancelButton.addEventListener("click", closeModal);

        overlay.addEventListener("click", event => {
            if (event.target === overlay) {
                closeModal();
            }
        });

        itemForm.addEventListener("submit", event => {
            event.preventDefault();

            if (!itemForm.reportValidity()) return;

            const item = {};

            category.fields.forEach(field => {
                const input = itemForm.elements[field.name];
                item[field.name] = input.value.trim();
            });

            const hasValue = Object.values(item).some(Boolean);

            if (!hasValue) return;

            if (isEditing) {
                medicalData[category.key][itemIndex] = item;
            } else {
                medicalData[category.key].push(item);
            }

            renderItems(categoryName);
            showMessage("Unsaved changes. Click Save Medical Information to store them.");

            closeModal();
        });
    }

    // --------------------------------------------------
    // DELETE ITEM
    // --------------------------------------------------

    function deleteItem(categoryName, itemIndex) {
        const category = categories[categoryName];

        if (!category) return;

        const confirmed = window.confirm(
            `Delete this ${category.title.toLowerCase()} record?`
        );

        if (!confirmed) return;

        medicalData[category.key].splice(itemIndex, 1);

        renderItems(categoryName);

        showMessage(
            "Item removed from the form. Click Save Medical Information to confirm."
        );
    }

    // --------------------------------------------------
    // ADD BUTTONS
    // --------------------------------------------------

    document.querySelectorAll("[data-add-item]").forEach(button => {
        button.addEventListener("click", () => {
            const categoryName = button.dataset.addItem;
            openItemForm(categoryName);
        });
    });

    // --------------------------------------------------
    // LOAD MEDICAL INFORMATION
    // --------------------------------------------------

    async function loadMedicalInformation() {
        try {
            showMessage("Loading medical information...");

            const response = await fetch(API_URL, {
                method: "GET",
                credentials: "same-origin"
            });

            if (response.status === 401) {
                throw new Error(
                    "Your session has expired. Please log in again."
                );
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to load medical information."
                );
            }

            const loadedData = data.medical_information || {};

            medicalData = {
                conditions: Array.isArray(loadedData.conditions)
                    ? loadedData.conditions : [],

                allergies: Array.isArray(loadedData.allergies)
                    ? loadedData.allergies : [],

                medications: Array.isArray(loadedData.medications)
                    ? loadedData.medications : [],

                medical_history: Array.isArray(loadedData.medical_history)
                    ? loadedData.medical_history : [],

                additional_notes:
                    typeof loadedData.additional_notes === "string"
                        ? loadedData.additional_notes : ""
            };

            notesField.value = medicalData.additional_notes;

            renderAllItems();

            showMessage("");

        } catch (error) {
            console.error("Medical information loading error:", error);
            showMessage(error.message, "error");
        }
    }

    // --------------------------------------------------
    // SAVE MEDICAL INFORMATION
    // --------------------------------------------------

    form.addEventListener("submit", async event => {
        event.preventDefault();

        if (isSaving) return;

        isSaving = true;
        saveButton.disabled = true;

        medicalData.additional_notes = notesField.value.trim();

        try {
            showMessage("Saving medical information...");

            const csrfToken = await getCSRFToken();

            const response = await fetch(API_URL, {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                credentials: "same-origin",
                body: JSON.stringify({
                    medical_information: medicalData
                })
            });

            const data = await response.json();

            if (response.status === 401) {
                throw new Error(
                    "Your session has expired. Please log in again."
                );
            }

            if (!response.ok) {
                throw new Error(
                    data.error ||
                    data.message ||
                    "Failed to save medical information."
                );
            }

            showMessage(
                "Medical information saved successfully.",
                "success"
            );

        } catch (error) {
            console.error("Medical information save error:", error);
            showMessage(error.message, "error");

        } finally {
            isSaving = false;
            saveButton.disabled = false;
        }
    });

    // --------------------------------------------------
    // INITIALIZATION
    // --------------------------------------------------

    await loadMedicalInformation();
}