const BASE_URL = "http://127.0.0.1:5000";

// =======================
// REGISTER
// =======================
document.getElementById("registerForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const response = await fetch(`${BASE_URL}/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ username, password })
    });

    const data = await response.json();
    alert(data.message || data.error);

    if (response.ok) {
        window.location.href = "login.html";
    }
});


// =======================
// LOGIN
// =======================
document.getElementById("loginForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const response = await fetch(`${BASE_URL}/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ username, password })
    });

    const data = await response.json();

    if (response.ok) {
        localStorage.setItem("token", data.access_token);
        alert("Login successful");
        window.location.href = "dashboard.html";
    } else {
        alert(data.error);
    }
});


// =======================
// UPLOAD FILE
// =======================
document.getElementById("uploadForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();

    const token = localStorage.getItem("token");
    const fileInput = document.getElementById("file");
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    const response = await fetch(`${BASE_URL}/upload`, {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${token}`
        },
        body: formData
    });

    const data = await response.json();
    alert(data.message || data.error);

    if (response.ok) {
        loadFiles();
    }
});


// =======================
// LOAD FILES
// =======================
async function loadFiles() {
    const token = localStorage.getItem("token");

    const response = await fetch(`${BASE_URL}/files`, {
        headers: {
            "Authorization": `Bearer ${token}`
        }
    });

    const files = await response.json();

    const fileList = document.getElementById("fileList");
    fileList.innerHTML = "";

    files.forEach(file => {
        const li = document.createElement("li");
        li.innerHTML = `
            ${file.filename}
            <button onclick="downloadFile(${file.id})">Download</button>
        `;
        fileList.appendChild(li);
    });
}


// =======================
// DOWNLOAD
// =======================
function downloadFile(id) {
    const token = localStorage.getItem("token");

    window.open(`${BASE_URL}/download/${id}?token=${token}`);
}


// =======================
// LOGOUT
// =======================
function logout() {
    localStorage.removeItem("token");
    window.location.href = "login.html";
}