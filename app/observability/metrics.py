# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 8
# Métricas agregadas reais de uso (não zeros fixos)
from threading import Lock
import time


class MetricsStore:
    def __init__(self):
        self._lock = Lock()
        self.requests_total = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.latencies_ms = []  # lista de latências observadas
        self.total_cost_usd = 0.0

    def record_request(self, latency_ms: float, cost_usd: float, cache_hit: bool):
        """Registra uma requisição real concluída."""
        with self._lock:
            self.requests_total += 1
            if cache_hit:
                self.cache_hits += 1
            else:
                self.cache_misses += 1
            self.latencies_ms.append(latency_ms)
            self.total_cost_usd += cost_usd

    def snapshot(self) -> dict:
        with self._lock:
            lat = sorted(self.latencies_ms)
            p95 = lat[int(len(lat) * 0.95) - 1] if lat else 0.0
            total_requests = self.requests_total
            cache_total = self.cache_hits + self.cache_misses
            cache_hit_rate = (self.cache_hits / cache_total) if cache_total else 0.0
            return {
                "requests_total": total_requests,
                "cache_hits": self.cache_hits,
                "cache_misses": self.cache_misses,
                "cache_hit_rate": round(cache_hit_rate, 4),
                "p95_latency_ms": round(p95, 2),
                "total_cost_usd": round(self.total_cost_usd, 6),
            }


# Instância única da aplicação
metrics_store = MetricsStore()


def get_metrics() -> dict:
    """Retorna o snapshot atual das métricas agregadas."""
    return metrics_store.snapshot()


def record_request(latency_ms: float, cost_usd: float, cache_hit: bool) -> None:
    """Atalho para registrar uma requisição na métrica global."""
    metrics_store.record_request(latency_ms, cost_usd, cache_hit)
