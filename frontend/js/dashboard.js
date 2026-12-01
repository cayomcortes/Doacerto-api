exigirLogin();

const rotulosStatus = {
  agendado: "Agendado",
  concluido: "Concluído",
  cancelado: "Cancelado",
};

function sair() {
  limparToken();
  window.location.href = "index.html";
}

function formatarData(iso) {
  return new Date(iso).toLocaleString("pt-BR");
}

async function carregarPerfil() {
  try {
    const perfil = await requisicaoApi("/auth/perfil");
    document.getElementById("infoPerfil").innerHTML = `
      <strong>${perfil.nome_completo}</strong> — ${perfil.email}<br/>
      Tipo sanguíneo: <strong>${perfil.tipo_sanguineo || "não informado"}</strong><br/>
      Última doação: ${perfil.data_ultima_doacao || "nenhuma registrada ainda"}
    `;
  } catch (e) {
    document.getElementById("infoPerfil").textContent = e.message;
  }
}

async function carregarAgendamentos() {
  const corpo = document.getElementById("corpoTabelaAgendamentos");
  try {
    const agendamentos = await requisicaoApi("/agendamentos/meus");
    if (agendamentos.length === 0) {
      corpo.innerHTML = '<tr><td colspan="4">Você ainda não tem agendamentos.</td></tr>';
      return;
    }
    corpo.innerHTML = agendamentos
      .map(
        (a) => `
      <tr>
        <td>${formatarData(a.data_hora)}</td>
        <td>${a.local}</td>
        <td><span class="etiqueta ${a.status}">${rotulosStatus[a.status]}</span></td>
        <td>${a.observacoes || "-"}</td>
      </tr>`
      )
      .join("");
  } catch (e) {
    corpo.innerHTML = `<tr><td colspan="4">${e.message}</td></tr>`;
  }
}

async function carregarEstoque() {
  const corpo = document.getElementById("corpoTabelaEstoque");
  try {
    const itens = await requisicaoApi("/estoque");
    corpo.innerHTML = itens
      .map((i) => {
        const baixo = i.unidades_disponiveis < i.minimo;
        return `<tr>
          <td>${i.tipo_sanguineo}</td>
          <td>${i.unidades_disponiveis}</td>
          <td><span class="etiqueta ${baixo ? "baixo" : "normal"}">${baixo ? "Estoque baixo" : "Normal"}</span></td>
        </tr>`;
      })
      .join("");
  } catch (e) {
    corpo.innerHTML = `<tr><td colspan="3">${e.message}</td></tr>`;
  }
}

async function agendarDoacao() {
  const dataHora = document.getElementById("agDataHora").value;
  const local = document.getElementById("agLocal").value.trim();
  const observacoes = document.getElementById("agObservacoes").value.trim();
  const elErro = document.getElementById("erroAgendamento");
  const elSucesso = document.getElementById("sucessoAgendamento");
  elErro.textContent = "";
  elSucesso.textContent = "";

  if (!dataHora || !local) {
    elErro.textContent = "Informe data/horário e local.";
    return;
  }

  try {
    await requisicaoApi("/agendamentos", {
      method: "POST",
      body: JSON.stringify({
        data_hora: new Date(dataHora).toISOString(),
        local,
        observacoes,
      }),
    });
    elSucesso.textContent = "Agendamento realizado com sucesso!";
    document.getElementById("agDataHora").value = "";
    document.getElementById("agLocal").value = "";
    document.getElementById("agObservacoes").value = "";
    carregarAgendamentos();
  } catch (e) {
    elErro.textContent = e.message;
  }
}

carregarPerfil();
carregarAgendamentos();
carregarEstoque();
