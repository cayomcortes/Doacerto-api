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

function mostrarAba(aba) {
  document.getElementById("abaAgendamentos").style.display = aba === "agendamentos" ? "block" : "none";
  document.getElementById("abaEstoque").style.display = aba === "estoque" ? "block" : "none";
  document.querySelectorAll(".abas a").forEach((a) => a.classList.remove("ativa"));
  event.target.classList.add("ativa");
}

async function carregarAgendamentos() {
  const corpo = document.getElementById("corpoTabelaAgendamentos");
  const filtro = document.getElementById("filtroStatus").value;
  const consulta = filtro ? `?filtro_status=${filtro}` : "";
  try {
    const agendamentos = await requisicaoApi(`/agendamentos${consulta}`);
    if (agendamentos.length === 0) {
      corpo.innerHTML = '<tr><td colspan="5">Nenhum agendamento encontrado.</td></tr>';
      return;
    }
    corpo.innerHTML = agendamentos
      .map((a) => {
        const acoes =
          a.status === "agendado"
            ? `<button class="botao-pequeno confirmar" onclick="atualizarStatus(${a.id}, 'concluido')">Concluir</button>
               <button class="botao-pequeno perigo" onclick="atualizarStatus(${a.id}, 'cancelado')">Cancelar</button>`
            : "-";
        return `<tr>
          <td>#${a.doador_id}</td>
          <td>${formatarData(a.data_hora)}</td>
          <td>${a.local}</td>
          <td><span class="etiqueta ${a.status}">${rotulosStatus[a.status]}</span></td>
          <td>${acoes}</td>
        </tr>`;
      })
      .join("");
  } catch (e) {
    corpo.innerHTML = `<tr><td colspan="5">${e.message}</td></tr>`;
  }
}

async function atualizarStatus(id, status) {
  try {
    await requisicaoApi(`/agendamentos/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    carregarAgendamentos();
    carregarEstoque();
  } catch (e) {
    alert(e.message);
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
          <td>
            <input type="number" min="0" value="${i.unidades_disponiveis}" id="unidades_${i.tipo_sanguineo}" style="width:80px" />
          </td>
          <td>${i.minimo}</td>
          <td><span class="etiqueta ${baixo ? "baixo" : "normal"}">${baixo ? "Estoque baixo" : "Normal"}</span></td>
          <td><button class="botao-pequeno confirmar" onclick="salvarEstoque('${i.tipo_sanguineo}')">Salvar</button></td>
        </tr>`;
      })
      .join("");
  } catch (e) {
    corpo.innerHTML = `<tr><td colspan="5">${e.message}</td></tr>`;
  }
}

async function salvarEstoque(tipoSanguineo) {
  const valor = parseInt(document.getElementById(`unidades_${tipoSanguineo}`).value, 10);
  try {
    await requisicaoApi(`/estoque/${encodeURIComponent(tipoSanguineo)}`, {
      method: "PATCH",
      body: JSON.stringify({ unidades_disponiveis: valor }),
    });
    carregarEstoque();
  } catch (e) {
    alert(e.message);
  }
}

carregarAgendamentos();
carregarEstoque();
