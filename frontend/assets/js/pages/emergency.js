
function makeCode() {
    return String(Math.floor(100000 + Math.random() * 900000));
}

function verifyContact() {
    const token = document.getElementById("verifyInput").value.trim();
    const output = document.getElementById("contactResult");

    if (!token) {
        output.innerHTML = `
            <div class="notice">
                Masukkan token verifikasi simulasi terlebih dahulu.
            </div>
        `;
        return;
    }

    output.innerHTML = `
        <div class="notice">
            <b>Verifikasi simulasi berhasil.</b>
            Kontak darurat dapat menerbitkan kode.
        </div>
    `;

    document.getElementById("contactIssue").style.display = "block";
}

function issueContactCode() {
    document.getElementById("contactCode").textContent = makeCode();

    alert("Emergency Access Code simulasi berhasil diterbitkan.");
}

window.verifyContact = verifyContact;
window.issueContactCode = issueContactCode;
