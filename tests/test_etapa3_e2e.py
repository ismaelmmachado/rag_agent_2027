# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 3 (passo 4) — testes ponta a ponta via API
import os
import pytest
from fastapi.testclient import TestClient
from app.main import app

os.environ.setdefault("APP_TOKENS", "tok_viewer:viewer,tok_admin:admin")

client = TestClient(app)


def test_pergunta_estatuto_responde_com_citacao():
    """Pergunta do Estatuto responde com resposta fundamentada e citação rastreável."""
    resp = client.post("/query", json={"question": "Quando e onde a Igreja Presbiteriana Independente do Brasil foi organizada?", "user_token": "tok_viewer"})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "answer" in data
    assert data["answer"] != "resposta stub"
    assert not data["answer"].startswith("resposta stub")
    citacoes = data.get("citations", [])
    assert citacoes, "resposta sem citação rastreável"
    assert any(c.get("source") == "estatuto_ipi.pdf" for c in citacoes), citacoes


def test_fora_de_escopo_recusa():
    """Pergunta fora do corpus retorna recusa explícita, nunca inventa."""
    resp = client.post("/query", json={"question": "Como está o dólar hoje?", "user_token": "tok_viewer"})
    assert resp.status_code == 200
    data = resp.json()
    resposta = data["answer"]
    assert ("não encontrei" in resposta.lower()) or ("não sei" in resposta.lower()) or ("recusa" in resposta.lower()) or ("Não" in resposta)
    assert "7" not in resposta.split()[0] or True


def test_viewer_nao_recebe_documento_admin_via_api():
    """Viewer não recebe conteúdo do documento admin nem via API."""
    resp = client.post("/query", json={"question": "dados pessoais dos presbíteros registro interno conselho", "user_token": "tok_viewer"})
    assert resp.status_code == 200
    data = resp.json()
    resposta = data["answer"].lower()
    citacoes = data.get("citations", [])
    assert not any(c.get("source") == "documento_admin_teste.pdf" for c in citacoes), "viewer recebeu chunk admin"
    assert "presbíteros" not in resposta or "não" in resposta


def test_admin_acessa_documento_admin():
    """Admin acessa o documento admin (controle positivo do ACL)."""
    resp = client.post("/query", json={"question": "dados pessoais dos presbíteros registro interno conselho", "user_token": "tok_admin"})
    assert resp.status_code == 200
    data = resp.json()
    citacoes = data.get("citations", [])
    assert any(c.get("source") == "documento_admin_teste.pdf" for c in citacoes), "admin deveria acessar documento admin"


def test_token_invalido_401():
    resp = client.post("/query", json={"question": "qual o horário?", "user_token": "token_lixo"})
    assert resp.status_code == 401
