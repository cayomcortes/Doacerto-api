const URL_API = "http://localhost:8000";

function obterToken() {
  return localStorage.getItem("token");
}

function salvarToken(token) {
  localStorage.setItem("token", token);
}

function limparToken() {
  localStorage.removeItem("token");
}

function exigirLogin() {
  if (!obterToken()) {
    window.location.href = "index.html";
  }
}

async function requisicaoApi(caminho, opcoes = {}) {
  const cabecalhos = opcoes.headers || {};
  const token = obterToken();
  if (token) cabecalhos["Authorization"] = `Bearer ${token}`;
  if (opcoes.body && !(opcoes.body instanceof URLSearchParams)) {
    cabecalhos["Content-Type"] = "application/json";
  }

  let resposta;
  try {
    resposta = await fetch(`${URL_API}${caminho}`, { ...opcoes, headers: cabecalhos });
  } catch (e) {
    throw new Error(
      "Não foi possível conectar à API. Verifique se o backend está rodando em " +
        URL_API
    );
  }

  if (!resposta.ok) {
    const erro = await resposta.json().catch(() => ({ detail: resposta.statusText }));
    throw new Error(erro.detail || "Erro na requisição");
  }
  if (resposta.status === 204) return null;
  return resposta.json();
}
