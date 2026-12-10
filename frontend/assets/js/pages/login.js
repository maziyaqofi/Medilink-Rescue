
// Mengambil elemen form login
const loginForm = document.getElementById("login-form");

loginForm.addEventListener("submit", async event => {

    // Mencegah form melakukan reload halaman
    event.preventDefault();

    // Mengambil input username dan password
    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    const loginButton = document.getElementById("login-button");
    const errorMessage = document.getElementById("login-error");

    // Menampilkan status proses login
    loginButton.disabled = true;
    loginButton.textContent = "Signing in...";
    errorMessage.textContent = "";

    // Mengirim kredensial ke fungsi autentikasi utama
    const result = await loginStaff(username, password);

    if (!result.success) {
        // Menampilkan pesan jika login gagal
        errorMessage.textContent = result.message;

        loginButton.disabled = false;
        loginButton.textContent = "Sign In";

        return;
    }

    // Login berhasil, aplikasi akan ditampilkan
    console.log("Login successful");
});
