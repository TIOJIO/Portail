const API_URL = "http://localhost:8000";

function redirectLogin() {
  alert("Authentik doit être configuré pour fournir l'URL de login OIDC.");
}

async function loadProjects() {
  const token = document.getElementById("token").value;

  const res = await fetch(`${API_URL}/projects`, {
    headers: { Authorization: `Bearer ${token}` }
  });

  const data = await res.json();

  const ul = document.getElementById("projects");
  ul.innerHTML = "";

  data.forEach(p => {
    const li = document.createElement("li");
    li.textContent = `${p.id} - ${p.name}`;
    ul.appendChild(li);
  });
}

async function createProject() {
  const token = document.getElementById("token").value;
  const name = document.getElementById("projectName").value;
  const description = document.getElementById("projectDesc").value;

  await fetch(`${API_URL}/projects`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify({ name, description })
  });

  loadProjects();
}