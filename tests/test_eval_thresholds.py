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
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        pytest.skip("OPENAI_API_KEY não configurada — avaliação real impossível (Fase 4 bloqueada)")
    from tests.run_evals import run_evals
    metrics = run_evals()
    targets = {"faithfulness": 0.85, "answer_relevance": 0.80, "context_precision": 0.75, "context_recall": 0.80}
    for k, target in targets.items():
        assert metrics[k] >= target, f"{k} below target {target}"
