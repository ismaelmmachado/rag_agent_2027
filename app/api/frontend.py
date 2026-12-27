# Issue #23 — frontend mínimo viewer/admin sobre a API real.
# A página não embute token nenhum: cada papel usa o token digitado
# pelo usuário, e a API continua decidindo identidade por APP_TOKENS.
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

_PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>RAG Governável — viewer × admin</title>
<style>
body { font-family: system-ui, sans-serif; margin: 2rem; max-width: 1100px; }
.paineis { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
.painel { border: 1px solid #999; border-radius: 8px; padding: 1rem; }
label { display: block; margin: .5rem 0 .2rem; }
input, textarea { width: 100%; box-sizing: border-box; }
pre { white-space: pre-wrap; word-break: break-word; background: #f4f4f4; padding: .5rem; }
.recusa { color: #b00; font-weight: bold; }
</style>
</head>
<body>
<h1>RAG Governável — mesma pergunta, dois papéis</h1>
<p>Demonstração da ACL: a mesma pergunta é enviada como <b>viewer</b> e
como <b>admin</b> para a API real. Nenhum token fica embutido nesta
página; digite os tokens configurados em <code>APP_TOKENS</code>.</p>

<label for="pergunta">Pergunta</label>
<textarea id="pergunta" rows="3"></textarea>
<label for="token-viewer">Token viewer</label>
<input id="token-viewer" type="password" autocomplete="off">
<label for="token-admin">Token admin</label>
<input id="token-admin" type="password" autocomplete="off">
<p><button id="enviar" type="button">Perguntar nos dois papéis</button></p>

<div class="paineis">
  <section class="painel" id="painel-viewer"><h2>viewer</h2><div class="saida"></div></section>
  <section class="painel" id="painel-admin"><h2>admin</h2><div class="saida"></div></section>
</div>

<script>
function esc(texto) {
  const div = document.createElement("div");
  div.textContent = texto == null ? "" : String(texto);
  return div.innerHTML;
}

async function perguntar(papel, token, pergunta) {
  const saida = document.querySelector("#painel-" + papel + " .saida");
  saida.innerHTML = "<p>Consultando…</p>";
  let resp;
  try {
    resp = await fetch("/query", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: pergunta, user_token: token})
    });
  } catch (e) {
    saida.innerHTML = "<p>Erro de rede ao chamar a API.</p>";
    return;
  }
  if (resp.status === 401) {
    saida.innerHTML = "<p class='recusa'>Token inválido ou ausente (401). " +
      "Confira o token digitado para o papel " + esc(papel) + ".</p>";
    return;
  }
  const corpo = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    const detalhe = (corpo.detail && corpo.detail.error) || corpo.detail || resp.status;
    saida.innerHTML = "<p class='recusa'>Recusa da API (" + resp.status + "): " +
      esc(detalhe) + "</p>";
    return;
  }
  let html = "<p>" + esc(corpo.answer) + "</p>";
  const citacoes = corpo.citations || [];
  if (citacoes.length) {
    html += "<h3>Citações</h3><ul>" + citacoes.map(c =>
      "<li>" + esc(c.source) + " — página " + esc(c.page_number) + "</li>"
    ).join("") + "</ul>";
  } else {
    html += "<p><i>Sem citações.</i></p>";
  }
  // Auditoria da issue #22 a partir da resposta, com o mesmo token.
  if (corpo.request_id) {
    const aud = await fetch("/audit/" + corpo.request_id, {
      headers: {"X-User-Token": token}
    });
    if (aud.ok) {
      const registro = await aud.json();
      if (String(registro.decision || "").startsWith("recusa")) {
        html += "<p class='recusa'>Recusa registrada: " + esc(registro.decision) + "</p>";
      }
      html += "<h3>Auditoria</h3><pre>" +
        esc(JSON.stringify(registro, null, 2)) + "</pre>";
    } else {
      html += "<p>Auditoria indisponível (" + aud.status + ").</p>";
    }
  }
  saida.innerHTML = html;
}

document.getElementById("enviar").addEventListener("click", () => {
  const pergunta = document.getElementById("pergunta").value;
  perguntar("viewer", document.getElementById("token-viewer").value, pergunta);
  perguntar("admin", document.getElementById("token-admin").value, pergunta);
});
</script>
</body>
</html>
"""


@router.get("/", response_class=HTMLResponse)
async def frontend():
    return HTMLResponse(content=_PAGINA)
