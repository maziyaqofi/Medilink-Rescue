const routes = {
    "/dashboard": {
        title: "Dashboard",
        file: "home",
        css: "dashboard"
    },

    "/personal-information": {
        title: "Personal Information",
        file: "personal-information",
        css: "personal-information"
    },

    "/medical-information": {
        title: "Medical Information",
        file: "medical-information",
        css: "medical-information"
    },

    "/emergency-contacts": {
        title: "Emergency Contacts",
        file: "emergency-contacts",
        css: "emergency-contacts"
    },

    "/privacy-consent": {
        title: "Privacy & Consent",
        file: "privacy-consent",
        css: "privacy-consent"
    },

    "/my-qr": {
        title: "My QR Code",
        file: "my-qr",
        css: "my-qr"
    },

    "/account-settings": {
        title: "Account Settings",
        file: "account-settings",
        css: "account-settings"
    }
};

const authRoutes = ["/", "/login", "/register"];

// Application state
let currentPatient = null;
let isNavigating = false;
let loadedComponents = false;
let currentPage = null;

// 2. APPLICATION INITIALIZATION
document.addEventListener("DOMContentLoaded", initializeApp);

function normalizePath(path) {
    if (path.length > 1 && path.endsWith("/")) {
        return path.slice(0, -1);
    }

    return path;
}

async function initializeApp() {
    const app = document.querySelector(".app");

    app.classList.add("login-mode");

    window.addEventListener("popstate", handleRoute);

    try {
        currentPatient = await getCurrentPatient();

        const path = normalizePath(window.location.pathname);

        if (currentPatient) {
            if (authRoutes.includes(path) || !routes[path]) {
                history.replaceState({}, "", "/dashboard");
                await showApplication("/dashboard");
            } else {
                await showApplication(path);
            }
        } else {
            const authPath = path === "/register"
                ? "/register"
                : "/login";

            history.replaceState({}, "", authPath);

            await showLoginPage(
                authPath === "/register" ? "register" : "login"
            );
        }

    } catch (error) {
        console.error("Application initialization error:", error);
        await showLoginPage("login");

    } finally {
        app.classList.remove("auth-check");
    }
}

// 3. AUTHENTICATION CHECK

async function getCurrentPatient() {
    try {
        const response = await fetch("/api/patient-auth/me", {
            credentials: "same-origin"
        });

        if (!response.ok) {
            return null;
        }

        const data = await response.json();

        return data.patient?.id ? data.patient : null;

    } catch (error) {
        console.error("Authentication error:", error);
        return null;
    }
}

// Menampilkan profil user

function updateHeaderUser() {
    const avatar = document.getElementById("user-avatar");
    const username = document.getElementById("user-name");

    if (!avatar || !username || !currentPatient) {
        return;
    }

    const name = currentPatient.username || "User";

    username.textContent = name;
    avatar.textContent = name.charAt(0).toUpperCase();
}


// 4. ROUTING

async function navigate(path, replace = false) {
    if (replace) {
        history.replaceState({}, "", path);
    } else {
        history.pushState({}, "", path);
    }

    await handleRoute();
}


async function handleRoute() {
    if (isNavigating) return;

    isNavigating = true;

    try {
        const path = normalizePath(window.location.pathname);

        if (currentPatient) {

            if (!routes[path]) {
                history.replaceState({}, "", "/dashboard");
                await showApplication("/dashboard");
            } else {
                await showApplication(path);
            }

        } else {

            if (path !== "/login" && path !== "/register") {
                history.replaceState({}, "", "/login");
            }

            const mode = path === "/register"
                ? "register"
                : "login";

            await showLoginPage(mode);
        }

    } catch (error) {
        console.error("Route error:", error);

    } finally {
        isNavigating = false;
    }
}

// 5. AUTHENTICATION PAGE

async function showLoginPage(mode = "login") {
    const app = document.querySelector(".app");

    app.classList.add("login-mode");

    // Reset application state.
    // Important when logging out and logging in again.
    loadedComponents = false;
    currentPage = null;

    // Remove old sidebar and header.
    document.getElementById("sidebar-container").innerHTML = "";
    document.getElementById("header-container").innerHTML = "";

    // Load authentication page.
    await loadPage("login", "Authentication");

    const loginSection = document.getElementById("login-section");
    const registerSection = document.getElementById("register-section");

    if (loginSection && registerSection) {
        loginSection.hidden = mode !== "login";
        registerSection.hidden = mode !== "register";
    }
}

// 6. PATIENT APPLICATION

async function showApplication(path) {
    const app = document.querySelector(".app");
    const route = routes[path];

    if (!route) return;

    // Keep the application hidden while loading.
    app.classList.add("login-mode");

    // Load sidebar and header.
    if (!loadedComponents) {

        await loadComponent(
            "sidebar-container",
            "components/sidebar.html"
        );

        await loadComponent(
            "header-container",
            "components/header.html"
        );

        loadedComponents = true;

        setupNavigation();
        setupLogout();
        updateHeaderUser();
    }

    updateHeaderUser();

    // Load page only when route changes.
    if (currentPage !== route.file) {

        await loadPage(
            route.file,
            route.title,
            route.css
        );

        currentPage = route.file;
    }

    // Update active sidebar menu.
    updateActiveNavigation(path);

    // Reveal application after loading.
    app.classList.remove("login-mode");
}

// 7. LOAD COMPONENTS

async function loadComponent(containerId, filePath) {
    const response = await fetch(filePath);

    if (!response.ok) {
        throw new Error(`Failed to load ${filePath}`);
    }

    document.getElementById(containerId).innerHTML =
        await response.text();
}

// 8. LOAD PAGE

async function loadPage(
    fileName,
    title = "Authentication",
    cssName = fileName
) {
    const response = await fetch(`pages/${fileName}.html`);

    if (!response.ok) {
        throw new Error(`Page ${fileName} not found`);
    }

    document.getElementById("page-container").innerHTML =
        await response.text();

    // Load page-specific CSS and JavaScript.
    await loadPageCSS(cssName);
    await loadPageScript(fileName);

    // Update breadcrumb.
    const breadcrumb = document.getElementById("breadcrumb");

    if (breadcrumb) {
        breadcrumb.textContent = `Medilink Rescue / ${title}`;
    }

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

// 9. PAGE-SPECIFIC JAVASCRIPT

async function loadPageScript(pageName) {
    const scripts = {
        login: "assets/js/pages/login.js",
        "personal-information": "assets/js/pages/personal-information.js",
        "medical-information": "assets/js/pages/medical-information.js",
        "emergency-contacts": "assets/js/pages/emergency-contacts.js",
        "privacy-consent": "assets/js/pages/privacy-consent.js",
        "my-qr": "assets/js/pages/my-qr.js",
        "account-settings": "assets/js/pages/account-settings.js"
    };

    const oldScript = document.getElementById("page-script");

    if (oldScript) {
        oldScript.remove();
    }

    if (!scripts[pageName]) return;

    const script = document.createElement("script");

    script.id = "page-script";
    script.src = scripts[pageName];

    document.body.appendChild(script);

    await new Promise((resolve, reject) => {
        script.onload = resolve;
        script.onerror = () => reject(
            new Error(`Failed to load ${script.src}`)
        );
    });
}

// 10. NAVIGATION


function setupNavigation() {
    const routeMap = {
        home: "/dashboard",
        "personal-information": "/personal-information",
        "medical-information": "/medical-information",
        "emergency-contacts": "/emergency-contacts",
        "privacy-consent": "/privacy-consent",
        "my-qr": "/my-qr",
        "account-settings": "/account-settings"
    };

    document.querySelectorAll(".nav button").forEach(button => {
        button.onclick = () => {
            const path = routeMap[button.dataset.page];

            if (path) {
                navigate(path);
            }
        };
    });
}


// Update active sidebar menu
function updateActiveNavigation(path) {
    document.querySelectorAll(".nav button").forEach(button => {
        const targetPath = {
            home: "/dashboard",
            "personal-information": "/personal-information",
            "medical-information": "/medical-information",
            "emergency-contacts": "/emergency-contacts",
            "privacy-consent": "/privacy-consent",
            "my-qr": "/my-qr",
            "account-settings": "/account-settings"
        }[button.dataset.page];

        button.classList.toggle("active", targetPath === path);
    });
}


// 11. LOGOUT BUTTON

function setupLogout() {
    const button = document.getElementById("logout-button");

    if (button) {
        button.onclick = logoutPatient;
    }
}

// 12. CSRF TOKEN

async function getCSRFToken() {
    const response = await fetch("/api/csrf-token", {
        credentials: "same-origin",
        cache: "no-store"
    });

    if (!response.ok) {
        throw new Error("Failed to get CSRF token.");
    }

    const data = await response.json();

    return data.csrf_token;
}

// 13. PATIENT LOGIN

async function loginPatient(identifier, password) {
    try {
        const csrfToken = await getCSRFToken();

        const response = await fetch("/api/patient-auth/login", {
            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },

            credentials: "same-origin",

            body: JSON.stringify({
                identifier,
                password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            return {
                success: false,
                message: data.error || "Login failed."
            };
        }

        // Verify patient session.
        currentPatient = await getCurrentPatient();

        if (!currentPatient) {
            return {
                success: false,
                message: "Unable to verify patient session."
            };
        }

        // Reset page state.
        currentPage = null;

        // Navigate to dashboard.
        await navigate("/dashboard", true);

        return {
            success: true,
            message: "Login successful."
        };

    } catch (error) {
        console.error("Login error:", error);

        return {
            success: false,
            message: "Unable to connect to server."
        };
    }
}

// 14. PATIENT LOGOUT

async function logoutPatient() {
    const button = document.getElementById("logout-button");

    if (button) {
        button.disabled = true;
    }

    try {
        const csrfToken = await getCSRFToken();

        const response = await fetch("/api/patient-auth/logout", {
            method: "POST",

            headers: {
                "X-CSRFToken": csrfToken
            },

            credentials: "same-origin"
        });

        if (!response.ok) {
            throw new Error("Logout failed.");
        }

        // Clear patient state.
        currentPatient = null;

        // Reset application state.
        currentPage = null;
        loadedComponents = false;

        // Change URL.
        history.replaceState({}, "", "/login");

        // Display login page.
        await showLoginPage("login");

    } catch (error) {
        console.error("Logout error:", error);

        alert("An error occurred while logging out.");

        if (button) {
            button.disabled = false;
        }
    }
}

// 15. PAGE-SPECIFIC CSS

async function loadPageCSS(cssName) {
    const styles = {
        login: "assets/css/pages/login.css",
        dashboard: "assets/css/pages/dashboard.css",
        "personal-information": "assets/css/pages/personal-information.css",
        "medical-information": "assets/css/pages/medical-information.css",
        "emergency-contacts": "assets/css/pages/emergency-contacts.css",
        "privacy-consent": "assets/css/pages/privacy-consent.css",
        "my-qr": "assets/css/pages/my-qr.css",
        "account-settings": "assets/css/pages/account-settings.css"
    };

    const oldStyle = document.getElementById("page-style");

    if (oldStyle) {
        oldStyle.remove();
    }

    if (!styles[cssName]) {
        return;
    }

    const link = document.createElement("link");
    link.id = "page-style";
    link.rel = "stylesheet";
    link.href = styles[cssName];

    document.head.appendChild(link);

    await new Promise((resolve, reject) => {
        link.onload = resolve;
        link.onerror = () => reject(
            new Error(`Failed to load CSS: ${link.href}`)
        );
    });
}