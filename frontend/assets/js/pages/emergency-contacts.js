function initializeEmergencyContacts() {
    const contactList = document.getElementById("emergency-contacts-list");
    const addButton = document.getElementById("add-emergency-contact");
    const primaryDisplay = document.getElementById("primary-contact-display");

    let contacts = [];
    let nextId = 1;

    function renderContacts() {
        if (contacts.length === 0) {
            contactList.innerHTML = `
                <div class="contacts-empty">
                    <span class="empty-icon">📇</span>
                    <h4>No emergency contacts yet</h4>
                    <p>Add someone you trust to be your emergency contact.</p>
                </div>
            `;

            primaryDisplay.innerHTML = `
                <div class="primary-empty">
                    No primary contact selected yet.
                </div>
            `;
            return;
        }

        contactList.innerHTML = contacts.map(contact => `
            <div class="contact-item">
                <div class="contact-details">
                    <h4>${escapeHTML(contact.name)}</h4>
                    <p>${escapeHTML(contact.relationship)}</p>
                    <p>${escapeHTML(contact.phone)}</p>
                    ${contact.isPrimary
                        ? '<span class="primary-badge">Primary Contact</span>'
                        : ''}
                </div>

                <div class="contact-actions">
                    <button type="button" data-action="primary" data-id="${contact.id}">
                        ${contact.isPrimary ? "Primary" : "Set Primary"}
                    </button>
                    <button type="button" data-action="edit" data-id="${contact.id}">
                        Edit
                    </button>
                    <button type="button" data-action="delete" data-id="${contact.id}">
                        Delete
                    </button>
                </div>
            </div>
        `).join("");

        const primary = contacts.find(contact => contact.isPrimary);

        primaryDisplay.innerHTML = primary
            ? `<div class="primary-contact">
                    <h4>${escapeHTML(primary.name)}</h4>
                    <p>${escapeHTML(primary.relationship)}</p>
                    <p>${escapeHTML(primary.phone)}</p>
               </div>`
            : `<div class="primary-empty">No primary contact selected yet.</div>`;
    }

    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[char]);
    }

    addButton.addEventListener("click", () => {
        const name = prompt("Enter contact name:");
        if (!name || !name.trim()) return;

        const relationship = prompt("Enter relationship:");
        if (!relationship || !relationship.trim()) return;

        const phone = prompt("Enter phone number:");
        if (!phone || !phone.trim()) return;

        contacts.push({
            id: nextId++,
            name: name.trim(),
            relationship: relationship.trim(),
            phone: phone.trim(),
            isPrimary: contacts.length === 0
        });

        renderContacts();
    });

    contactList.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = Number(button.dataset.id);
        const action = button.dataset.action;
        const contact = contacts.find(item => item.id === id);

        if (!contact) return;

        if (action === "delete") {
            if (!confirm(`Delete ${contact.name}?`)) return;

            contacts = contacts.filter(item => item.id !== id);

            if (!contacts.some(item => item.isPrimary) && contacts.length > 0) {
                contacts[0].isPrimary = true;
            }
        }

        if (action === "primary") {
            contacts.forEach(item => {
                item.isPrimary = item.id === id;
            });
        }

        if (action === "edit") {
            const name = prompt("Contact name:", contact.name);
            if (name === null || !name.trim()) return;

            const relationship = prompt(
                "Relationship:",
                contact.relationship
            );
            if (relationship === null || !relationship.trim()) return;

            const phone = prompt("Phone number:", contact.phone);
            if (phone === null || !phone.trim()) return;

            contact.name = name.trim();
            contact.relationship = relationship.trim();
            contact.phone = phone.trim();
        }

        renderContacts();
    });

    renderContacts();
}
initializeEmergencyContacts();