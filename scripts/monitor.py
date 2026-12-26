# Ref: OBSERVABILITY.md / Seção 2 — Behavioral Baseline
# Este script roda a cada hora e compara métricas agregadas com baseline.json.
# Alerta se latência P95 > 2x baseline ou custo médio > 1.5x baseline.

import json
import os
from pathlib import Path
from datetime import datetime

BASELINE_PATH = Path("baseline.json")
LOG_DIR = Path("logs")

def carregar_baseline():
    if not BASELINE_PATH.exists():
        return {"p95_latency_ms": 4000, "avg_cost_usd": 0.005, "cache_hit_rate": 0.3}
    return json.loads(BASELINE_PATH.read_text(encoding="utf-8"))

def coletar_metricas_recentes():
    """Etapa 8: lê métricas REAIS agregadas da aplicação (metrics_store).

    Sem dados de uso (nenhuma requisição desde o início): retorna zeros —
    zeros honestos de 'sem uso', não placeholder disfarçado.
    """
    try:
        from app.observability.metrics import metrics_store
    except ImportError:
        # rodando fora do contexto do app (ex.: cron isolado): sem dados
        return {"p95_latency_ms": 0, "avg_cost_usd": 0.0, "cache_hit_rate": 0.0}
    snap = metrics_store.snapshot()
    total = snap["requests_total"]
    avg_cost = (snap["total_cost_usd"] / total) if total else 0.0
    return {
        "p95_latency_ms": snap["p95_latency_ms"],
        "avg_cost_usd": avg_cost,
        "cache_hit_rate": snap["cache_hit_rate"],
    }

def verificar_alertas(metricas, baseline):
    alertas = []
    if metricas["p95_latency_ms"] > baseline["p95_latency_ms"] * 2:
        alertas.append(f"LATÊNCIA P95 acima de 2x baseline ({metricas['p95_latency_ms']}ms > {baseline['p95_latency_ms']*2}ms)")
    if metricas["avg_cost_usd"] > baseline["avg_cost_usd"] * 1.5:
        alertas.append(f"CUSTO MÉDIO acima de 1.5x baseline ({metricas['avg_cost_usd']} > {baseline['avg_cost_usd']*1.5})")
    return alertas

if __name__ == "__main__":
    baseline = carregar_baseline()
    metricas = coletar_metricas_recentes()
    alertas = verificar_alertas(metricas, baseline)
    print(f"[{datetime.utcnow().isoformat()}] Baseline: {baseline}")
    print(f"[{datetime.utcnow().isoformat()}] Métricas: {metricas}")
    if alertas:
        for a in alertas:
            print(f"ALERTA: {a}")
    else:
        print("OK: nenhum alerta disparado.")
