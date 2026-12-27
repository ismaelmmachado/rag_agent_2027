"""Testes-contrato da Etapa 8R — orçamento e métricas reais no servidor.

Escritos por Zeus (arquiteto/juiz), revalidados em 2026-12-27 sobre a master c40692e (pós-merge da 6R):
6 falhando pelo motivo certo, 2 guardas passando. Detalhe na issue da 8R. Regra do protocolo: arquivo de teste de Zeus é
intocável; alterar assert reprova a etapa automaticamente.

Contrato que estes testes cobram (detalhe na issue da 8R):
- Orçamento acumulado NO SERVIDOR por usuário/sessão, sem confiar no
  header X-Session-Cost do cliente; teto lido de SESSION_BUDGET_LIMIT;
  bloqueio 429 antes da geração quando o acumulado já estourou.
- Custo calculado dos tokens reais e do preço real do modelo usado;
  preço genérico "llm" removido de MODEL_PRICES.
- /metrics reflete custo/latência reais da rodada e quebra custo por
  classe de sensibilidade do dado.
- Log de auditoria (generation_stats) registra classe do dado, rota e
  provedor/modelo de cada geração, sem conteúdo sensível — campos da
  política de roteamento do gateway (issue #12) nascendo no FinOps.
"""
import pytest


def _client(monkeypatch, token):
    monkeypatch.setenv("APP_TOKENS", token)
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


def _pergunta_unica(sufixo):
    return f"qual o horário de funcionamento do escritório {sufixo}?"


def _gerador_caro(monkeypatch, chamadas):
    """Substitui a geração por resposta longa de modelo com preço > 0,
    para o custo por requisição ser mensurável sem chamada real de LLM."""
    import app.api.query as query_mod

    def fake_generate(question, context_chunks):
        chamadas.append(question)
        return {
            "answer": "resposta fundamentada " * 400,
            "citations": [],
            "generator": "gpt-4o-mini",
        }

    monkeypatch.setattr(query_mod, "generate_answer", fake_generate)


def _teto_baixo(monkeypatch, valor=1e-9):
    import app.api.query as query_mod
    import app.finops.budget as budget_mod
    monkeypatch.setattr(budget_mod, "SESSION_BUDGET_LIMIT", valor)
    if hasattr(query_mod, "SESSION_BUDGET_LIMIT"):
        monkeypatch.setattr(query_mod, "SESSION_BUDGET_LIMIT", valor)


class TestOrcamentoNoServidor:
    def test_header_do_cliente_nao_bloqueia_sozinho(self, monkeypatch):
        """X-Session-Cost é declaração do cliente, não fato: sessão nova
        no servidor não pode ser bloqueada só porque o header diz 99."""
        client = _client(monkeypatch, "tok_8r_h:viewer")
        with client:
            resp = client.post(
                "/query",
                json={"question": _pergunta_unica("alfa"),
                      "user_token": "tok_8r_h"},
                headers={"X-Session-Cost": "99.0"},
            )
            assert resp.status_code != 429, (
                "orçamento ainda confia no header do cliente"
            )

    def test_custo_acumula_no_servidor_e_bloqueia(self, monkeypatch):
        """Sem header nenhum: a primeira consulta real registra custo no
        servidor; a segunda, com o teto já estourado pelo acumulado,
        recebe 429. Quem não declara nada não escapa do orçamento."""
        chamadas = []
        _gerador_caro(monkeypatch, chamadas)
        _teto_baixo(monkeypatch)
        client = _client(monkeypatch, "tok_8r_a:viewer")
        with client:
            r1 = client.post(
                "/query",
                json={"question": _pergunta_unica("bravo"),
                      "user_token": "tok_8r_a"},
            )
            assert r1.status_code == 200
            r2 = client.post(
                "/query",
                json={"question": _pergunta_unica("charlie"),
                      "user_token": "tok_8r_a"},
            )
            assert r2.status_code == 429, (
                "custo não acumula no servidor: segunda consulta passou "
                "com o teto estourado e sem header do cliente"
            )

    def test_bloqueio_acontece_antes_da_geracao(self, monkeypatch):
        """Sessão estourada: generate_answer não é chamado na consulta
        bloqueada — orçamento que só percebe depois de gerar não é teto."""
        chamadas = []
        _gerador_caro(monkeypatch, chamadas)
        _teto_baixo(monkeypatch)
        client = _client(monkeypatch, "tok_8r_b:viewer")
        with client:
            client.post(
                "/query",
                json={"question": _pergunta_unica("delta"),
                      "user_token": "tok_8r_b"},
            )
            antes = len(chamadas)
            resp = client.post(
                "/query",
                json={"question": _pergunta_unica("eco"),
                      "user_token": "tok_8r_b"},
            )
            assert resp.status_code == 429
            assert len(chamadas) == antes, (
                "geração foi chamada mesmo com orçamento estourado"
            )


class TestCustoDosTokensReais:
    def test_custo_registrado_bate_com_tokens_e_preco(self, monkeypatch):
        """O cost_usd do log é calculate_cost(prompt_tokens,
        completion_tokens, modelo) da própria requisição, e o
        total_cost_usd de /metrics aumenta esse mesmo valor."""
        import app.api.query as query_mod
        from app.finops.budget import calculate_cost

        chamadas = []
        _gerador_caro(monkeypatch, chamadas)
        logs = []
        monkeypatch.setattr(
            query_mod, "log_request",
            lambda **kw: logs.append(kw),
        )
        client = _client(monkeypatch, "tok_8r_c:viewer")
        with client:
            antes = client.get("/metrics").json()["total_cost_usd"]
            resp = client.post(
                "/query",
                json={"question": _pergunta_unica("foxtrot"),
                      "user_token": "tok_8r_c"},
            )
            assert resp.status_code == 200
            depois = client.get("/metrics").json()["total_cost_usd"]
        stats = logs[-1]["generation_stats"]
        esperado = calculate_cost(
            stats["prompt_tokens"], stats["completion_tokens"],
            stats["model"],
        )
        assert esperado > 0
        assert stats["cost_usd"] == pytest.approx(esperado)
        assert depois - antes == pytest.approx(esperado, abs=1e-6)

    def test_preco_generico_llm_removido(self):
        """'llm' não é modelo: preço genérico inventado sai de
        MODEL_PRICES e calculate_cost falha alto para ele, como para
        qualquer modelo desconhecido."""
        from app.finops.budget import MODEL_PRICES, calculate_cost
        assert "llm" not in MODEL_PRICES
        with pytest.raises(ValueError):
            calculate_cost(prompt_tokens=10, completion_tokens=10,
                           model="llm")


class TestMetricasEAuditoria:
    def test_metrics_reflete_a_rodada(self, monkeypatch):
        """Depois de consulta real, /metrics mostra requests_total
        crescendo e p95 > 0 — snapshot, não zeros fixos. (Guarda:
        já passa na base da 6R; protege contra regressão.)"""
        client = _client(monkeypatch, "tok_8r_m:viewer")
        with client:
            antes = client.get("/metrics").json()
            client.post(
                "/query",
                json={"question": _pergunta_unica("golfe"),
                      "user_token": "tok_8r_m"},
            )
            depois = client.get("/metrics").json()
            assert depois["requests_total"] > antes["requests_total"]
            assert depois["p95_latency_ms"] > 0
            assert depois["total_cost_usd"] >= antes["total_cost_usd"]

    def test_log_registra_classe_rota_e_provedor(self, monkeypatch):
        """Política de gateway (issue #12) no log de auditoria: cada
        geração registra a classe de sensibilidade do dado, a rota e o
        provedor/modelo usados — sem conteúdo sensível. Sem esses
        campos, não há como provar que dado interno nunca foi para
        tier gratuito."""
        import app.api.query as query_mod

        logs = []
        monkeypatch.setattr(
            query_mod, "log_request",
            lambda **kw: logs.append(kw),
        )
        client = _client(monkeypatch, "tok_8r_g:viewer")
        with client:
            resp = client.post(
                "/query",
                json={"question": _pergunta_unica("hotel"),
                      "user_token": "tok_8r_g"},
            )
            assert resp.status_code == 200
        stats = logs[-1]["generation_stats"]
        assert stats.get("data_class") in (
            "publica", "interna", "sensivel",
        ), f"data_class ausente ou inválida no log: {stats}"
        assert stats.get("route"), "rota ausente no log de auditoria"
        assert stats.get("provider"), "provedor ausente no log"

    def test_metrics_quebra_custo_por_classe(self, monkeypatch):
        """/metrics expõe o custo acumulado por classe de dado
        (cost_by_data_class), para o FinOps enxergar quanto cada classe
        consumiu e em qual rota o dinheiro foi."""
        client = _client(monkeypatch, "tok_8r_k:viewer")
        with client:
            client.post(
                "/query",
                json={"question": _pergunta_unica("india"),
                      "user_token": "tok_8r_k"},
            )
            snap = client.get("/metrics").json()
        assert isinstance(snap.get("cost_by_data_class"), dict), (
            "cost_by_data_class ausente em /metrics"
        )
        assert set(snap["cost_by_data_class"]) <= {
            "publica", "interna", "sensivel",
        }
