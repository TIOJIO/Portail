const AUTH_BASE = "http://localhost:9000/application/o/";
const CLIENT_ID = "geotasks-client";
const REDIRECT_URI = "http://localhost:8080/callback.html";

const API_BASE_URL = "http://localhost:8000";

function updateAuthUI() {
  const token = localStorage.getItem("access_token");
  const authStatus = document.getElementById("authStatus");
  const tokenBox = document.getElementById("tokenBox");

  if (token) {
    authStatus.textContent = "Statut : Connecté ✅";
    authStatus.className = "status success";
    tokenBox.style.display = "block";
    tokenBox.textContent = token;
  } else {
    authStatus.textContent = "Statut : Non connecté ❌";
    authStatus.className = "status error";
    tokenBox.style.display = "none";
    tokenBox.textContent = "";
  }
}

function loginWithAuthentik() {
  const authUrl =
    AUTH_BASE +
    "authorize/?" +
    new URLSearchParams({
      client_id: CLIENT_ID,
      response_type: "code",
      redirect_uri: REDIRECT_URI,
      scope: "openid profile email",
    });

  window.location.href = authUrl;
}

function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("id_token");
  localStorage.removeItem("refresh_token");

  alert("Déconnecté !");
  updateAuthUI();
}

function getAuthHeaders() {
  const token = localStorage.getItem("access_token");

  if (!token) {
    alert("Tu dois te connecter avant !");
    throw new Error("No access_token found");
  }

  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

async function loadProjects() {
  try {
    const response = await fetch(`${API_BASE_URL}/projects`, {
      method: "GET",
      headers: getAuthHeaders(),
    });

    if (!response.ok) {
      throw new Error("Erreur API: " + response.status);
    }

    const projects = await response.json();

    const list = document.getElementById("projectsList");
    list.innerHTML = "";

    projects.forEach((p) => {
      const li = document.createElement("li");
      li.textContent = `${p.id} - ${p.name}`;
      list.appendChild(li);
    });
  } catch (err) {
    console.error(err);
    alert("Impossible de charger les projets. Vérifie backend + token.");
  }
}

async function createProject() {
  const projectName = document.getElementById("projectName").value;

  if (!projectName) {
    alert("Le nom du projet est obligatoire.");
    return;
  }

  try {
    const response = await fetch(`${API_BASE_URL}/projects`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ name: projectName }),
    });

    if (!response.ok) {
      throw new Error("Erreur API: " + response.status);
    }

    alert("Projet créé !");
    document.getElementById("projectName").value = "";
    loadProjects();
  } catch (err) {
    console.error(err);
    alert("Erreur création projet. Vérifie backend + token.");
  }
}

updateAuthUI();