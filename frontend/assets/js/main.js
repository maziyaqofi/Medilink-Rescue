// Daftar halaman aplikasi.
const pageNames = {
    home: "Dashboard",
    patient: "Daftar Pasien",
    "patient-create": "Pendaftaran Pasien",
    "patient-detail": "Detail Pasien",
    staff: "Portal Medical Staff",
    emergency: "Emergency Page"
};

// Menjalankan aplikasi setelah DOM selesai dimuat
document.addEventListener("DOMContentLoaded", async () => {
    try {
        // Memuat komponen sidebar dan header
        await loadComponent("sidebar-container", "components/sidebar.html");
        await loadComponent("header-container", "components/header.html");

        // Memeriksa status autentikasi Medical Staff
        await checkAuthentication();

        // Mengatur navigasi sidebar
        document.querySelectorAll(".nav button").forEach(button => {
            button.addEventListener("click", () => {
                console.log("Sidebar clicked:", button.dataset.page);

                navigateTo(button.dataset.page);
            });
        });

        // Mengatur navigasi dari tombol di dalam halaman
        document.getElementById("page-container")
            .addEventListener("click", event => {

                const button = event.target.closest("[data-navigate]");

                if (button) {
                    navigateTo(button.dataset.navigate);
                }
            });

        // Mengatur tombol logout
        document.getElementById("logout-button")
            .addEventListener("click", logoutStaff);

    } catch (error) {
        console.error("Application error:", error);
    }
});


/*
 * Memuat komponen HTML
 */
async function loadComponent(containerId, filePath) {
    const response = await fetch(filePath);

    if (!response.ok) {
        throw new Error(`Gagal memuat ${filePath}`);
    }

    document.getElementById(containerId).innerHTML =
        await response.text();
}


/*
 * Memeriksa session Medical Staff melalui backend
 */
async function checkAuthentication() {
    try {
        const response = await fetch("/api/auth/me", {
            method: "GET",
            credentials: "same-origin"
        });

        // Jika session tidak tersedia, tampilkan halaman login
        if (!response.ok) {
            showLoginPage();
            return;
        }

        const data = await response.json();

        if (data.authenticated) {
            // Menampilkan aplikasi jika sudah login
            showApplication(data.username);
        } else {
            showLoginPage();
        }

    } catch (error) {
        console.error("Authentication error:", error);
        showLoginPage();
    }
}


/*
 * Menampilkan halaman login
 */
function showLoginPage() {
    // Sembunyikan komponen aplikasi utama
    document.querySelector(".app").classList.add("login-mode");

    // Memuat halaman login
    loadPage("login");
}


/*
 * Menampilkan aplikasi setelah login
 */
function showApplication(username) {
    // Menampilkan sidebar dan header
    document.querySelector(".app").classList.remove("login-mode");

    // Menampilkan username Medical Staff pada header
    const usernameElement = document.getElementById("staff-username");
    const avatarElement = document.getElementById("staff-avatar");

    if (usernameElement) {
        usernameElement.textContent = username;
    }

    if (avatarElement) {
        avatarElement.textContent = username.charAt(0).toUpperCase();
    }

    // Menampilkan Dashboard
    loadPage("home");

    console.log(`Medical Staff login: ${username}`);
}


/*
 * Memproses login Medical Staff
 */
async function loginStaff(username, password) {
    try {
        const response = await fetch("/api/auth/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "same-origin",
            body: JSON.stringify({
                username: username,
                password: password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            return {
                success: false,
                message: data.error || "Login gagal."
            };
        }

        // Memuat aplikasi setelah login berhasil
        showApplication(data.username);

        return {
            success: true,
            message: data.message
        };

    } catch (error) {
        console.error("Login error:", error);

        return {
            success: false,
            message: "Tidak dapat terhubung ke server."
        };
    }
}


/*
 * Memproses logout Medical Staff
 */
async function logoutStaff() {
    try {
        const response = await fetch("/api/auth/logout", {
            method: "POST",
            credentials: "same-origin"
        });

        if (!response.ok) {
            throw new Error("Logout gagal.");
        }

        // Mengarahkan kembali ke halaman login
        showLoginPage();

    } catch (error) {
        console.error("Logout error:", error);
        alert("Terjadi kesalahan saat logout.");
    }
}


// Mengatur navigasi halaman
function navigateTo(pageName) {

    // Mencegah pengguna membuka halaman login melalui navigasi biasa
    if (pageName === "login") {
        return;
    }

    // Hanya halaman yang terdaftar yang boleh dimuat
    if (!pageNames[pageName]) {
        return;
    }

    loadPage(pageName);
}


/*
 * Memuat halaman aplikasi
 */
async function loadPage(pageName) {
    const response = await fetch(`pages/${pageName}.html`);

    if (!response.ok) {
        throw new Error(`Halaman ${pageName} tidak ditemukan`);
    }

    document.getElementById("page-container").innerHTML =
        await response.text();

    // Memuat JavaScript khusus halaman
    await loadPageScript(pageName);

    // Memperbarui breadcrumb
    const breadcrumb = document.getElementById("breadcrumb");

    if (breadcrumb) {
        breadcrumb.textContent =
            `Medilink Rescue / ${pageNames[pageName] || "Login"}`;
    }

    // Memperbarui navigasi aktif
    document.querySelectorAll(".nav button").forEach(button => {
        const isActive = button.dataset.page === pageName;

        button.classList.toggle("active", isActive);
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
}


/*
 * Memuat JavaScript sesuai halaman
 */
async function loadPageScript(pageName) {
    // Daftar JavaScript khusus setiap halaman.
    const scripts = {
        patient: "pages/patient.js",
        "patient-create": "pages/patient-create.js",
        "patient-detail": "pages/patient-detail.js",
        staff: "pages/staff.js",
        emergency: "pages/emergency.js",
        login: "pages/login.js"
    };

    // Menghapus script halaman sebelumnya
    const oldScript = document.getElementById("page-script");

    if (oldScript) {
        oldScript.remove();
    }

    if (!scripts[pageName]) {
        return;
    }

    // Memuat script halaman baru
    const script = document.createElement("script");

    script.id = "page-script";
    script.src = `assets/js/${scripts[pageName]}`;

    document.body.appendChild(script);

    // Menunggu script selesai dimuat
    await new Promise((resolve, reject) => {
        script.onload = resolve;
        script.onerror = () => reject(
            new Error(`Gagal memuat ${script.src}`)
        );
    });
}
