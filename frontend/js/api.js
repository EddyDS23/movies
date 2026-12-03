// Sustituye esta URL por la de tu API en Render, sin /docs.
const API_URL = "https://movies-z7pk.onrender.com";

async function apiRequest(endpoint, method = "GET", data = null) {
    const headers = {};
    const token = sessionStorage.getItem("token");
    if (endpoint !== "/login" && token) {
        headers.Authorization = `Bearer ${token}`;
    }
    const options = { method, headers };
    if (data !== null) {
        headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(data);
    }
    const response = await fetch(`${API_URL}${endpoint}`, options);
    if (response.status === 204) return null;
    const text = await response.text();
    let result = text;
    try { result = JSON.parse(text); } catch { /* Respuesta de texto */ }
    if (!response.ok) {
        if (response.status === 401 && endpoint !== "/login") logout();
        const detail = result?.detail ?? result?.message;
        throw new Error(typeof detail === "string" ? detail : `Error HTTP ${response.status}${detail ? ": " + JSON.stringify(detail) : ""}`);
    }
    return result;
}

function logout() {
    sessionStorage.removeItem("token");
    window.location.href = "index.html";
}

function showMessage(text, type = "") {
    const message = document.getElementById("message");
    message.textContent = text;
    message.className = type;
}
