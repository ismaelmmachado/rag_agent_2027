"""Testes-contrato da issue #23 — frontend viewer/admin.

Escritos por Zeus antes do código, revalidados sobre a master pós-#22:
vermelhos pelo motivo certo (não existe frontend) + guardas da API real.
Arquivo intocável: alterar assert reprova a melhoria automaticamente.

Contrato (issue #23):
- GET / serve a interface mínima (HTML) com campo de pergunta, campos
  de token viewer e admin digitados pelo usuário e painéis lado a lado
  para os dois papéis.
- Nenhum token embutido no frontend: a página servida não contém os
  tokens configurados nem os de exemplo; token vem só do que o usuário
  digita e a API continua negando token inválido (401).
- O fluxo usa a API real: a página chama POST /query com o token de
  cada papel e GET /audit/{request_id} (issue #22) a partir da
  resposta, com o token no header X-User-Token.
- Mesma pergunta nos dois papéis: diferença real quando há chunk admin
  relevante (viewer nunca recebe documento_admin_teste.pdf, admin
  recebe) e igualdade de fonte quando só há documento público.
- Recusa e token inválido aparecem como tal na interface, não como
  erro genérico (a página trata 401 e decisão de recusa da auditoria).
- Relatório docs/validation/ISSUE23_RELATORIO.md nas seis seções e
  README com instruções reais de uso local do frontend.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

PERGUNTA_ADMIN = "dados pessoais dos presbíteros registro interno conselho"
PERGUNTA_PUBLICA = (
    "Quando e onde a Igreja Presbiteriana Independente do Brasil "
    "foi organizada?"
)


def _client():
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


def _query(client, question, token):
    resp = client.post("/query", json={"question": question, "user_token": token})
    assert resp.status_code == 200, resp.text
    return resp.json()


class TestFrontendServido:
    def test_raiz_serve_interface_com_dois_papeis(self):
        client = _client()
        with client:
            resp = client.get("/")
            assert resp.status_code == 200, resp.text
            assert "text/html" in resp.headers.get("content-type", "")
            html = resp.text.lower()
            assert "viewer" in html and "admin" in html
            # campos de token e pergunta digitados pelo usuário
            assert html.count('type="password"') >= 2 or html.count("token") >= 2
            assert "pergunta" in html

    def test_frontend_chama_api_real_e_auditoria(self):
        client = _client()
        with client:
            html = client.get("/").text
            assert "/query" in html, "frontend não chama POST /query"
            assert "user_token" in html
            assert "/audit/" in html, "auditoria da #22 não acessível da resposta"
            assert "X-User-Token" in html
            assert "request_id" in html

    def test_nenhum_token_embutido_na_pagina(self):
        client = _client()
        with client:
            html = client.get("/").text
            for token in ("tok_viewer", "tok_admin", "tok_test",
                          "tok_viewer_exemplo", "tok_admin_exemplo"):
                assert token not in html, f"token embutido no frontend: {token}"

    def test_interface_trata_401_e_recusa_como_tal(self):
        client = _client()
        with client:
            html = client.get("/").text.lower()
            assert "401" in html, "interface não trata token inválido (401)"
            assert "inválido" in html or "invalido" in html
            assert "recusa" in html, "recusa não aparece como recusa"


class TestFluxoDoisPapeisApiReal:
    def test_mesma_pergunta_diferenca_real_com_chunk_admin(self):
        client = _client()
        with client:
            viewer = _query(client, PERGUNTA_ADMIN, "tok_viewer")
            admin = _query(client, PERGUNTA_ADMIN, "tok_admin")
            fontes_viewer = {c.get("source") for c in viewer["citations"]}
            fontes_admin = {c.get("source") for c in admin["citations"]}
            assert "documento_admin_teste.pdf" not in fontes_viewer, \
                "viewer recebeu chunk admin"
            assert "documento_admin_teste.pdf" in fontes_admin, \
                "admin deveria receber o chunk admin (controle positivo)"

    def test_mesma_pergunta_publica_igualdade_de_fonte(self):
        client = _client()
        with client:
            viewer = _query(client, PERGUNTA_PUBLICA, "tok_viewer")
            admin = _query(client, PERGUNTA_PUBLICA, "tok_admin")
            assert viewer["citations"] and admin["citations"]
            assert any(c.get("source") == "estatuto_ipi.pdf"
                       for c in viewer["citations"])
            assert any(c.get("source") == "estatuto_ipi.pdf"
                       for c in admin["citations"])

    def test_token_invalido_negado_na_api(self):
        client = _client()
        with client:
            resp = client.post(
                "/query",
                json={"question": PERGUNTA_PUBLICA, "user_token": "token_lixo"},
            )
            assert resp.status_code == 401

    def test_auditoria_acessivel_a_partir_da_resposta(self):
        client = _client()
        with client:
            corpo = _query(client, PERGUNTA_PUBLICA, "tok_viewer")
            resp = client.get(
                f"/audit/{corpo['request_id']}",
                headers={"X-User-Token": "tok_viewer"},
            )
            assert resp.status_code == 200, resp.text
            assert resp.json()["role"] == "viewer"
            # fronteira da #22 continua valendo pelo caminho do frontend
            admin = _query(client, PERGUNTA_ADMIN, "tok_admin")
            resp = client.get(
                f"/audit/{admin['request_id']}",
                headers={"X-User-Token": "tok_viewer"},
            )
            assert resp.status_code == 403


class TestDocumentacao:
    def test_relatorio_seis_secoes(self):
        relatorio = RAIZ / "docs" / "validation" / "ISSUE23_RELATORIO.md"
        assert relatorio.exists(), "relatório da issue #23 ausente"
        texto = relatorio.read_text(encoding="utf-8")
        for secao in ("Concluído", "Evidência", "Não concluído",
                      "Bloqueios", "Decisões", "Próximo passo"):
            assert secao in texto, f"seção ausente no relatório: {secao}"

    def test_readme_descreve_frontend(self):
        readme = (RAIZ / "README.md").read_text(encoding="utf-8").lower()
        assert "frontend" in readme
        assert "viewer" in readme and "admin" in readme
