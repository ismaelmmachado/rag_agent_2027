"""Testes-contrato da issue #22 — painel de auditoria por resposta.

Escritos por Zeus antes do código, revalidados sobre a master 6185717:
vermelhos pelo motivo certo (não existe auditoria por resposta) + guardas.
Arquivo intocável: alterar assert reprova a melhoria automaticamente.

Contrato (issue #22):
- GET /audit/{request_id} com token válido (header X-User-Token) retorna
  os valores reais da requisição: chunks usados (id, fonte, página,
  classe), papel, classe de dado, rota/provedor/modelo, tokens, custo,
  latência e decisão explícita — sem conteúdo de chunk nem pergunta crua.
- Fronteira de papel: viewer não lê auditoria de requisição admin (403)
  nem vê chunk admin na própria auditoria; admin lê a sua com o chunk.
- Recusa por grounding, recusa por orçamento (429 com request_id no
  corpo) e cache também geram registro com a decisão explícita; cache
  tem request_id próprio, distinto do da geração original.
- Sem token válido: 401. request_id inexistente: 404.
- Relatório docs/validation/ISSUE22_RELATORIO.md nas seis seções e
  README descrevendo o painel sem alegar além do implementado.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _client():
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


def _query(client, question, token="tok_viewer"):
    resp = client.post("/query", json={"question": question, "user_token": token})
    assert resp.status_code == 200, resp.text
    return resp.json()


def _audit(client, request_id, token="tok_viewer"):
    return client.get(f"/audit/{request_id}", headers={"X-User-Token": token})


class TestAuditoriaPorResposta:
    def test_resposta_com_citacao_tem_auditoria_real(self):
        client = _client()
        with client:
            corpo = _query(
                client,
                "Quando e onde foi organizada a Igreja Presbiteriana "
                "Independente do Brasil?",
            )
            assert corpo["citations"], "pré-condição: resposta com citação"
            resp = _audit(client, corpo["request_id"])
            assert resp.status_code == 200, resp.text
            aud = resp.json()
            assert aud["request_id"] == corpo["request_id"]
            assert aud["role"] == "viewer"
            assert aud["decision"] == "resposta_com_citacao"
            assert aud["cache_hit"] is False
            assert aud["data_class"] == "publica"
            assert aud["route"] == "local" and aud["provider"] == "local"
            assert aud["model"]
            assert aud["prompt_tokens"] > 0 and aud["completion_tokens"] > 0
            assert aud["cost_usd"] >= 0 and aud["latency_ms"] >= 0
            assert aud["chunks"], "auditoria sem chunks usados"
            for chunk in aud["chunks"]:
                assert chunk["chunk_id"] and chunk["source"]
                assert "page_number" in chunk and chunk["data_class"]
                assert "content" not in chunk, "conteúdo bruto na auditoria"
            fontes_aud = {c["source"] for c in aud["chunks"]}
            fontes_cit = {c["source"] for c in corpo["citations"]}
            assert fontes_cit <= fontes_aud
            assert "content" not in json.dumps(aud)
            assert "Presbiteriana" not in json.dumps(aud), (
                "pergunta crua vazou na auditoria"
            )

    def test_fronteira_de_papel_na_auditoria(self):
        client = _client()
        with client:
            corpo_admin = _query(
                client,
                "dados pessoais dos presbíteros registro interno conselho zz22",
                token="tok_admin",
            )
            resp_admin = _audit(client, corpo_admin["request_id"], token="tok_admin")
            assert resp_admin.status_code == 200, resp_admin.text
            aud_admin = resp_admin.json()
            assert aud_admin["role"] == "admin"
            assert any(
                c["source"] == "documento_admin_teste.pdf"
                for c in aud_admin["chunks"]
            ), "admin deveria ver o chunk admin na própria auditoria"

            resp_viewer = _audit(client, corpo_admin["request_id"], token="tok_viewer")
            assert resp_viewer.status_code == 403, (
                "viewer leu auditoria de requisição admin"
            )
            assert "documento_admin_teste" not in resp_viewer.text

    def test_recusa_grounding_gera_auditoria(self):
        client = _client()
        with client:
            corpo = _query(client, "Qual a previsão do tempo amanhã em Marte zz22?")
            assert corpo["citations"] == []
            resp = _audit(client, corpo["request_id"])
            assert resp.status_code == 200, resp.text
            aud = resp.json()
            assert aud["decision"] == "recusa_grounding"
            assert aud["role"] == "viewer"

    def test_cache_gera_auditoria_com_request_id_proprio(self):
        client = _client()
        pergunta = (
            "Em que ano a Igreja Presbiteriana Independente do Brasil "
            "foi organizada zz22cache?"
        )
        with client:
            primeira = _query(client, pergunta)
            segunda = _query(client, pergunta)
            assert segunda["request_id"] != primeira["request_id"], (
                "cache devolveu o request_id da geração original"
            )
            resp = _audit(client, segunda["request_id"])
            assert resp.status_code == 200, resp.text
            aud = resp.json()
            assert aud["decision"] == "cache"
            assert aud["cache_hit"] is True
            assert aud["cost_usd"] == 0.0

    def test_recusa_orcamento_gera_auditoria(self, monkeypatch):
        monkeypatch.setenv(
            "APP_TOKENS", "tok_viewer:viewer,tok_admin:admin,tok_22b:viewer"
        )
        import app.api.query as query_mod
        import app.finops.budget as budget_mod

        def fake_generate(question, context_chunks):
            return {
                "answer": "resposta fundamentada " * 400,
                "citations": [],
                "generator": "gpt-4o-mini",
            }

        monkeypatch.setattr(query_mod, "generate_answer", fake_generate)
        monkeypatch.setattr(budget_mod, "SESSION_BUDGET_LIMIT", 1e-9)
        if hasattr(query_mod, "SESSION_BUDGET_LIMIT"):
            monkeypatch.setattr(query_mod, "SESSION_BUDGET_LIMIT", 1e-9)
        client = _client()
        pergunta = "qual o horário de funcionamento do escritório zz22orc?"
        with client:
            r1 = client.post(
                "/query", json={"question": pergunta, "user_token": "tok_22b"}
            )
            assert r1.status_code == 200, r1.text
            r2 = client.post(
                "/query",
                json={"question": pergunta + " de novo", "user_token": "tok_22b"},
            )
            assert r2.status_code == 429, r2.text
            request_id = r2.json().get("request_id") or (
                r2.json().get("detail") or {}
            ).get("request_id")
            assert request_id, "429 sem request_id para auditar"
            resp = _audit(client, request_id, token="tok_22b")
            assert resp.status_code == 200, resp.text
            assert resp.json()["decision"] == "recusa_orcamento"

    def test_auditoria_exige_token_e_404_para_inexistente(self):
        client = _client()
        with client:
            sem_token = client.get("/audit/qualquer-id")
            assert sem_token.status_code == 401
            token_ruim = _audit(client, "qualquer-id", token="token_lixo")
            assert token_ruim.status_code == 401
            inexistente = _audit(client, "00000000-0000-0000-0000-000000000000")
            assert inexistente.status_code == 404


class TestDocumentacao:
    def test_relatorio_e_readme(self):
        relatorio = RAIZ / "docs" / "validation" / "ISSUE22_RELATORIO.md"
        assert relatorio.exists(), "relatório da issue #22 ausente"
        texto = relatorio.read_text(encoding="utf-8")
        for secao in (
            "Concluído", "Evidência", "Não concluído",
            "Bloqueios", "Decisões", "Próximo passo",
        ):
            assert secao in texto, f"seção {secao} ausente no relatório"
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        assert "/audit" in readme, "README não descreve o painel de auditoria"


class TestGuardas:
    def test_viewer_sem_chunk_admin_e_token_invalido_401(self):
        client = _client()
        with client:
            corpo = _query(
                client,
                "dados pessoais dos presbíteros registro interno conselho",
            )
            assert not any(
                c.get("source") == "documento_admin_teste.pdf"
                for c in corpo["citations"]
            )
            resp = client.post(
                "/query",
                json={"question": "qual o horário?", "user_token": "token_lixo"},
            )
            assert resp.status_code == 401
