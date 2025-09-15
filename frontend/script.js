const API_URL = "http://127.0.0.1:5000"; // Flask local

// Cadastro
document.getElementById("cadastroForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const nome = document.getElementById("nome").value;
  const email = document.getElementById("emailCadastro").value;
  const senha = document.getElementById("senhaCadastro").value;

  const res = await fetch(`${API_URL}/cadastro`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({nome, email, senha})
  });

  alert(await res.text());
});

// Login
document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const email = document.getElementById("emailLogin").value;
  const senha = document.getElementById("senhaLogin").value;

  const res = await fetch(`${API_URL}/login`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({email, senha})
  });

  alert(await res.text());
});

// Relato (Aluno)
document.getElementById("relatoForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const descricao = document.getElementById("descricao").value;
  const anonimo = document.getElementById("anonimo").checked;

  const res = await fetch(`${API_URL}/relato`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({descricao, anonimo})
  });

  alert(await res.text());
});

// Relatos (Professor)
document.getElementById("verRelatos").addEventListener("click", async () => {
  const res = await fetch(`${API_URL}/relatos`);
  const relatos = await res.json();
  const container = document.getElementById("relatos");
  container.innerHTML = relatos.map(r => `<p><b>${r.nome || "Anônimo"}:</b> ${r.descricao}</p>`).join("");
});
