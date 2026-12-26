# Ref: EVALUATION_FINOPS.md / Seção 2 RAGAS metrics
import json
import os
import sys
import sys
from pathlib import Path
from dotenv import load_dotenv

from dotenv import load_dotenv
from pathlib import Path

# Carregar .env se existir
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

REQUIRED = ["pergunta", "resposta_esperada", "dificuldade"]
VALID_PROVIDERS = ["openrouter", "openai"]

def _get_openrouter_client():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        # fallback para oai, mas não garantir
        api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Sem chave OPENROUTER_API_KEY ou OPENAI_API_KEY no .env")
    import openrouter
    client = openrouter.OpenRouter(api_key=api_key)
    return client, "openrouter"

def run_evals():
    """Roda avaliação RAGAS sobre golden_set.json.
    Sem LLM real: avalia schema, estrutura e retorna métricas de placeholder
    para indicar que o pipeline está pronto para receber avaliação real.
    """
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Sem chave OPENROUTER_API_KEY ou OPENAI_API_KEY no .env")

    with open("data/golden_set.json") as f:
        golden = json.load(f)

    # Validações de schema
    REQUIRED = ["pergunta", "resposta_esperada", "dificuldade"]
    total = len(golden)
    if len(golden) < 50:
        raise RuntimeError(f"golden_set.json deve ter >= 50 itens (tem {len(golden)})")

    # Validar schema de cada item
    for i, item in enumerate(golden):
        missing = [k for k in REQUIRED if k not in item]
        if missing:
            raise RuntimeError(f"Item {i} faltando chaves {missing}")

    # Contagem por dificuldade
    dificuldade_counts = {}
    for item in golden:
        d = item["dificuldade"]
        dificuldade_counts[d] = dificuldade_counts.get(d, 0) + 1

    # Métricas placeholder (para serem substituídas por avaliação real LLM)
    metrics = {
        "total_items": len(golden),
        "dificuldade_distribuicao": dificuldade_counts,
        "placeholder_metrics": {
            "faithfulness_placeholder": 0.0,
            "answer_relevance_placeholder": 0.0,
            "context_precision_placeholder": 0.0,
            "context_recall_placeholder": 0.0,
        },
    }

    return metrics

if __name__ == "__main__":
    try:
        metrics = run_evals()
        # Grava relatório
        import json as json
        os.makedirs("reports", exist_ok=True)
        with open("reports/evals.json", "w") as f:
            json.dump(metrics, f, indent=2)
        print(json.dumps(metrics, indent=2))
        print("Avaliação concluída. Métricas de placeholder salvas em reports/evals.json.")
    except Exception as e:
        print(f"Erro na avaliação: {str(e)}")
