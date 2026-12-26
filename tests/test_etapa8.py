# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 8
# Métricas agregadas reais, preços com falha alta, circuit breaker, monitor sobre dados reais
import pytest


class TestMetricasAgregadas:
    def test_metrics_reflete_n_consultas(self):
        """Após N consultas reais, /metrics reflete N (não zeros fixos)."""
        from fastapi.testclient import TestClient
        from app.main import app

        client = TestClient(app)
        with client:
            # roda N consultas autenticadas
            import os
            os.environ["APP_TOKENS"] = "tok_e8:viewer"
            for _ in range(3):
                client.post("/query", json={"question": "qual o horário?", "user_token": "tok_e8"})
            resp = client.get("/metrics")
            data = resp.json()
            assert data["requests_total"] >= 3, (
                f"/metrics não reflete o uso: {data}"
            )

    def test_metrics_conta_cache_hit_e_latencia(self):
        """Métricas agregadas incluem cache hit/miss e latência real (>= 0 ms
        medidos, não zeros literais fixos)."""
        from app.api.metrics import get_metrics
        m = get_metrics()
        assert "cache_hits" in m and "cache_misses" in m
        assert "p95_latency_ms" in m
        # latência real de uma requisição é > 0 quando há uso
        if m["requests_total"] > 0:
            assert m["p95_latency_ms"] > 0 or m["latencies_ms"] is not None


class TestPrecosReais:
    def test_modelo_desconhecido_falha_alto(self):
        """Modelo desconhecido NÃO custa zero: falha com erro claro."""
        from app.finops.budget import calculate_cost
        with pytest.raises(ValueError, match="modelo desconhecido|pre"):
            calculate_cost(prompt_tokens=10, completion_tokens=10, model="modelo-que-nao-existe")

    def test_precos_conhecidos_positivos(self):
        from app.finops.budget import calculate_cost
        custo = calculate_cost(prompt_tokens=1000, completion_tokens=500, model="gpt-4o-mini")
        assert custo > 0


class TestCircuitBreaker:
    def test_estouro_de_orcamento_bloqueia_antes_do_llm(self):
        """Sessão acima do limite: a próxima chamada é bloqueada ANTES de
        qualquer chamada ao LLM — com erro definido."""
        from app.finops.budget import SessionBudget, CostLimitExceeded, SESSION_BUDGET_LIMIT
        budget = SessionBudget()
        budget.total_cost = SESSION_BUDGET_LIMIT + 0.01
        # check_budget deve bloquear sem chamar LLM (levanta antes)
        with pytest.raises(CostLimitExceeded):
            budget.check_budget()
        # e a API responde 429 quando o orçamento estoura (contrato do plano)
        from fastapi.testclient import TestClient
        from app.main import app
        import os
        os.environ["APP_TOKENS"] = "tok_e8b:viewer"
        client = TestClient(app)
        with client:
            # simula sessão estourada via header
            resp = client.post(
                "/query",
                json={"question": "qual o horário?", "user_token": "tok_e8b"},
                headers={"X-Session-Cost": "99.0"},
            )
            assert resp.status_code == 429, (
                f"Estouro de orçamento não bloqueou: {resp.status_code}"
            )


class TestMonitorDadosReais:
    def test_monitor_le_metricas_reais(self):
        """monitor.py lê as métricas agregadas reais (não zeros placeholder)
        e alerta de verdade quando acima do baseline."""
        from app.observability.metrics import metrics_store
        # registra uso real na store
        metrics_store.record_request(latency_ms=9999.0, cost_usd=0.50, cache_hit=False)
        from scripts.monitor import coletar_metricas_recentes
        m = coletar_metricas_recentes()
        assert m["p95_latency_ms"] > 0, "monitor ainda lendo zeros: métricas não são reais"
        assert m["avg_cost_usd"] > 0

    def test_monitor_alerta_acima_baseline(self):
        from scripts.monitor import verificar_alertas
        alertas = verificar_alertas(
            {"p95_latency_ms": 99999, "avg_cost_usd": 9.9, "cache_hit_rate": 0.0},
            {"p95_latency_ms": 4000, "avg_cost_usd": 0.005, "cache_hit_rate": 0.3},
        )
        assert alertas, "monitor não alertou com métricas absurdas"
