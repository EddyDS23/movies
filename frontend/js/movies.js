const form = document.getElementById("movie-form");
const list = document.getElementById("movie-list");
const cancel = document.getElementById("cancel");
let editingId = null;

function resetForm() {
    editingId = null;
    form.reset();
    document.getElementById("form-title").textContent = "Nueva película";
    cancel.hidden = true;
}

async function getMovies() {
    const response = await apiRequest("/movieDB");
    const movies = Array.isArray(response) ? response : response?.data ?? response?.movies;
    if (!Array.isArray(movies)) throw new Error("Formato de listado desconocido. Revisa GET /movieDB.");
    list.replaceChildren();
    if (!movies.length) {
        const row = list.insertRow();
        const cell = row.insertCell();
        cell.colSpan = 7;
        cell.textContent = "No hay películas registradas.";
    }
    for (const movie of movies) {
        const row = list.insertRow();
        for (const field of ["id", "title", "overview", "year", "rating", "category"]) {
            row.insertCell().textContent = movie[field] ?? "";
        }
        const actions = row.insertCell();
        const edit = document.createElement("button");
        edit.textContent = "Editar";
        edit.addEventListener("click", () => editMovie(movie.id));
        const remove = document.createElement("button");
        remove.textContent = "Eliminar";
        remove.className = "danger";
        remove.addEventListener("click", () => deleteMovie(movie.id));
        actions.append(edit, remove);
    }
}

async function editMovie(id) {
    try {
        const response = await apiRequest(`/movieDB/${id}`);
        const movie = response?.data ?? response?.movie ?? response;
        if (!movie || typeof movie.title !== "string") throw new Error("Formato de película desconocido.");
        editingId = id;
        for (const field of ["title", "overview", "year", "rating", "category"]) {
            form.elements[field].value = movie[field] ?? "";
        }
        document.getElementById("form-title").textContent = "Editar película";
        cancel.hidden = false;
        form.scrollIntoView({ behavior: "smooth" });
    } catch (error) { showMessage(error.message, "error"); }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    const movie = {
        title: form.elements.title.value.trim(),
        overview: form.elements.overview.value.trim(),
        year: Number(form.elements.year.value),
        rating: Number(form.elements.rating.value),
        category: form.elements.category.value.trim()
    };
    try {
        if (editingId === null) {
            await apiRequest("/movieDB", "POST", movie);
        } else {
            // La ruta PATCH está en plural según OpenAPI.
            await apiRequest(`/moviesDB/${editingId}`, "PATCH", movie);
        }
        resetForm();
        showMessage("Película guardada correctamente.", "success");
        await getMovies();
    } catch (error) { showMessage(error.message, "error"); }
    finally { button.disabled = false; }
});

async function deleteMovie(id) {
    if (!confirm("¿Deseas eliminar esta película?")) return;
    try {
        await apiRequest(`/movieDB/${id}`, "DELETE");
        if (editingId === id) resetForm();
        showMessage("Película eliminada.", "success");
        await getMovies();
    } catch (error) { showMessage(error.message, "error"); }
}

cancel.addEventListener("click", resetForm);
document.getElementById("logout").addEventListener("click", logout);
if (!sessionStorage.getItem("token")) {
    logout();
} else {
    showMessage("Cargando películas...");
    getMovies().then(() => showMessage("")).catch(error => showMessage(error.message, "error"));
}
