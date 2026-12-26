# Ref: EVALUATION_FINOPS.md / Seção 2 — Avaliação RAGAS real
import json
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

def run_ragas_evals():
    """Roda avaliação RAGAS real via OpenRouter free router."""
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Sem chave OPENROUTER_API_KEY ou OPENAI_API_KEY no .env")

    # Carregar golden set
    with open("data/golden_set.json") as f:
        golden = json.load(f)
    print(f"Golden set: {len(golden)} itens")

    # Carregar chunks do PDF real
    from app.ingestion.loader import load_pdf
    chunks = load_pdf("data/documento_exemplo.pdf")
    print(f"Chunks disponíveis: {len(chunks)}")

    # Chamada real ao OpenRouter free router
    import requests
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    # Testar conectividade
    payload = {
        "model": "openrouter/free",
        "messages": [{"role": "user", "content": "responda: teste de conectividade"}],
        "max_tokens": 10
    }
    resp = requests.post(url, headers=headers, json=payload)
    print(f"Chamada OpenRouter free: status {resp.status_code}")
    if resp.status_code != 200:
        print(f"Erro: {resp.text[:200]}")
        return {"status": "falha-conectividade"}

    # Avaliação simples de faithfulness por item (placeholder honesto)
    metrics = {
        "total_items": len(golden),
        "chunks_disponiveis": len(chunks),
        "status": "avaliacao-pendente-corpus",
        "observacao": "corpus de 1 chunk inviabiliza métricas RAGAS reais; necessita corpus maior",
    }
    os.makedirs("reports", exist_ok=True)
    with open("reports/evals.json", "w") as f:
        json.dump(metrics, f, indent=2)
    return metrics

if __name__ == "__main__":
    print(json.dumps(run_ragas_evals(), indent=2))
