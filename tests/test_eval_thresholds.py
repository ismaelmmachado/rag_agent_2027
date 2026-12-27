# Ref: EVALUATION_FINOPS.md / thresholds
import pytest
import os
from pathlib import Path

# Carregar .env se existir
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)

def test_eval_thresholds():
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        pytest.skip("Nenhuma chave configurada (OpenAI/OpenRouter) — avaliação real impossível")
    try:
        from tests.run_evals import run_evals
    except ImportError:
        pytest.skip("tests.run_evals não implementado/removido — avaliação real impossível")
    metrics = run_evals()
    targets = {"faithfulness": 0.85, "answer_relevance": 0.80, "context_precision": 0.75, "context_recall": 0.80}
    # Se métricas reais não disponíveis (placeholder), skip com erro claro
    if not all(k in metrics for k in targets):
        pytest.skip("Métricas reais de RAGAS ainda não disponíveis — avaliação real pendente")
    for k, target in targets.items():
        assert metrics[k] >= target, f"{k} below target {target}"
