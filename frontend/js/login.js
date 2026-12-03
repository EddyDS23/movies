const form = document.getElementById("login-form");
form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    showMessage("Conectando con la API...");
    try {
        const response = await apiRequest("/login", "POST", {
            email: document.getElementById("email").value,
            password: document.getElementById("password").value
        });
        const token = typeof response === "string" ? response : response?.token ?? response?.access_token;
        if (typeof token !== "string" || token.split(".").length !== 3) {
            throw new Error("No se recibió un JWT válido. Revisa la respuesta de /login.");
        }
        sessionStorage.setItem("token", token);
        window.location.href = "movies.html";
    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        button.disabled = false;
    }
});
