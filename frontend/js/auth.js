function alternarFormularios() {
  const login = document.getElementById("cartaoLogin");
  const cadastro = document.getElementById("cartaoCadastro");
  login.style.display = login.style.display === "none" ? "block" : "none";
  cadastro.style.display = cadastro.style.display === "none" ? "block" : "none";
}

async function entrar() {
  const email = document.getElementById("emailLogin").value.trim();
  const senha = document.getElementById("senhaLogin").value;
  const elErro = document.getElementById("erroLogin");
  elErro.textContent = "";

  if (!email || !senha) {
    elErro.textContent = "Preencha e-mail e senha.";
    return;
  }

  try {
    // O formulário de login do FastAPI exige os nomes "username" e "password".
    const corpo = new URLSearchParams();
    corpo.append("username", email);
    corpo.append("password", senha);

    const dados = await requisicaoApi("/auth/login", { method: "POST", body: corpo });
    salvarToken(dados.access_token);

    const perfil = await requisicaoApi("/auth/perfil");
    if (perfil.perfil === "admin") {
      window.location.href = "admin.html";
    } else {
      window.location.href = "dashboard.html";
    }
  } catch (e) {
    elErro.textContent = e.message;
  }
}

async function cadastrar() {
  const nome_completo = document.getElementById("cadNome").value.trim();
  const email = document.getElementById("cadEmail").value.trim();
  const senha = document.getElementById("cadSenha").value;
  const telefone = document.getElementById("cadTelefone").value.trim();
  const tipo_sanguineo = document.getElementById("cadTipoSanguineo").value || null;

  const elErro = document.getElementById("erroCadastro");
  const elSucesso = document.getElementById("sucessoCadastro");
  elErro.textContent = "";
  elSucesso.textContent = "";

  if (!nome_completo || !email || !senha) {
    elErro.textContent = "Nome, e-mail e senha são obrigatórios.";
    return;
  }

  try {
    await requisicaoApi("/auth/cadastro", {
      method: "POST",
      body: JSON.stringify({ nome_completo, email, senha, telefone, tipo_sanguineo }),
    });
    elSucesso.textContent = "Cadastro realizado! Faça login para continuar.";
    setTimeout(alternarFormularios, 1200);
  } catch (e) {
    elErro.textContent = e.message;
  }
}
