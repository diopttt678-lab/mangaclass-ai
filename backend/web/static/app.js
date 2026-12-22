const form = document.querySelector("#project-form");
const message = document.querySelector("#form-message");
const list = document.querySelector("#library-list");

async function refreshLibrary() {
  const response = await fetch("/api/library");
  const data = await response.json();
  list.replaceChildren();
  if (!data.items.length) {
    list.innerHTML = "<p>Aucun projet pour le moment.</p>";
    return;
  }
  for (const item of data.items) {
    const card = document.createElement("article");
    card.className = "book-card";
    card.innerHTML = `
      <span class="status">${escapeHtml(item.status)}</span>
      <h3>${escapeHtml(item.title)}</h3>
      <p>${escapeHtml(item.description || "Sans description")}</p>`;
    list.appendChild(card);
  }
}

function escapeHtml(value) {
  const node = document.createElement("div");
  node.textContent = value;
  return node.innerHTML;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(form));
  const response = await fetch("/api/library", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload),
  });
  if (response.ok) {
    form.reset();
    message.textContent = "Projet ajouté.";
    refreshLibrary();
  } else {
    message.textContent = "Impossible d’ajouter le projet.";
  }
});

document.querySelector("#refresh").addEventListener("click", refreshLibrary);
refreshLibrary();
