
document.addEventListener("DOMContentLoaded", async () => {
    try {
        await loadComponent("sidebar-container", "components/sidebar.html");
        await loadComponent("header-container", "components/header.html");

        await loadPage("home");

        // Navigasi sidebar
        document.querySelectorAll(".nav button").forEach(button => {
            button.addEventListener("click", () => {
                loadPage(button.dataset.page);
            });
        });

        // Navigasi dari tombol di dalam halaman
        document.getElementById("page-container").addEventListener("click", event => {
            const button = event.target.closest("[data-navigate]");

            if (button) {
                loadPage(button.dataset.navigate);
            }
        });

    } catch (error) {
        console.error("Application error:", error);
    }
});

async function loadComponent(containerId, filePath) {
    const response = await fetch(filePath);

    if (!response.ok) {
        throw new Error(`Gagal memuat ${filePath}`);
    }

    document.getElementById(containerId).innerHTML =
        await response.text();
}

async function loadPage(pageName) {
    const response = await fetch(`pages/${pageName}.html`);

    if (!response.ok) {
        throw new Error(`Halaman ${pageName} tidak ditemukan`);
    }

    document.getElementById("page-container").innerHTML =
        await response.text();
        await loadPageScript(pageName);

    const pageNames = {
        home: "Dashboard",
        patient: "Pengelolaan Pasien",
        staff: "Portal Medical Staff",
        emergency: "Emergency Page"
    };

    document.getElementById("breadcrumb").textContent =
        `Medilink Rescue / ${pageNames[pageName]}`;

    document.querySelectorAll(".nav button").forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.page === pageName
        );
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
}



async function loadPageScript(pageName) {
    const scripts = {
        patient: "pages/patient.js",
        staff: "pages/staff.js",
        emergency: "pages/emergency.js"
    };

    const oldScript = document.getElementById("page-script");

    if (oldScript) {
        oldScript.remove();
    }

    if (!scripts[pageName]) return;

    const script = document.createElement("script");

    script.id = "page-script";
    script.src = `assets/js/${scripts[pageName]}`;

    document.body.appendChild(script);

    try {
        await new Promise((resolve, reject) => {
            script.onload = resolve;
            script.onerror = () => reject(
                new Error(`Gagal memuat ${script.src}`)
            );
        });
    } catch (error) {
        script.remove();
        throw error;
    }
}
