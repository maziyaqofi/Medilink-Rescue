(() => {
    // Elements
    const loginSection = document.getElementById("login-section");
    const registerSection = document.getElementById("register-section");

    const showRegisterButton = document.getElementById("show-register");
    const showLoginButton = document.getElementById("show-login");

    // Switch between login and registration
    showRegisterButton.addEventListener("click", () => {
        history.pushState({}, "", "/register");

        loginSection.hidden = true;
        registerSection.hidden = false;
    });

    showLoginButton.addEventListener("click", () => {
        history.pushState({}, "", "/login");

        registerSection.hidden = true;
        loginSection.hidden = false;
    });

    // Patient login
    document.getElementById("login-form").addEventListener(
        "submit",
        async event => {
            event.preventDefault();

            const identifier = document
                .getElementById("username").value.trim();

            const password = document
                .getElementById("password").value;

            const button = document.getElementById("login-button");
            const error = document.getElementById("login-error");

            button.disabled = true;
            button.textContent = "Signing in...";
            error.textContent = "";

            try {
                const result = await loginPatient(
                    identifier,
                    password
                );

                if (!result.success) {
                    error.textContent = result.message;
                    return;
                }

                console.log("Patient login successful");

            } catch (err) {
                console.error("Login error:", err);
                error.textContent = "Unable to connect to server.";

            } finally {
                button.disabled = false;
                button.textContent = "Sign In";
            }
        }
    );

    // Patient registration
    document.getElementById("register-form").addEventListener(
        "submit",
        async event => {
            event.preventDefault();

            const email = document
                .getElementById("register-email").value.trim();

            const username = document
                .getElementById("register-username").value.trim();

            const password = document
                .getElementById("register-password").value;

            const confirmPassword = document
                .getElementById("confirm-password").value;

            const button = document.getElementById("register-button");
            const error = document.getElementById("register-error");
            const success = document.getElementById("register-success");

            error.textContent = "";
            success.textContent = "";

            if (password !== confirmPassword) {
                error.textContent = "Passwords do not match.";
                return;
            }

            button.disabled = true;
            button.textContent = "Creating account...";

            try {
                const csrfToken = await getCSRFToken();

                const response = await fetch(
                    "/api/patient-auth/register",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json",
                            "X-CSRFToken": csrfToken
                        },
                        credentials: "same-origin",
                        body: JSON.stringify({
                            email,
                            username,
                            password
                        })
                    }
                );

                const data = await response.json();

                if (!response.ok) {
                    error.textContent =
                        data.error || "Registration failed.";
                    return;
                }

                success.textContent =
                    "Account created successfully. Please sign in.";

                document.getElementById("username").value = email;
                document.getElementById("password").value = "";

                document.getElementById("register-form").reset();

                setTimeout(() => {
                    history.replaceState({}, "", "/login");

                    registerSection.hidden = true;
                    loginSection.hidden = false;
                }, 1500);

            } catch (err) {
                console.error("Registration error:", err);
                error.textContent =
                    "Unable to connect to the server.";

            } finally {
                button.disabled = false;
                button.textContent = "Create Account";
            }
        }
    );
})();
