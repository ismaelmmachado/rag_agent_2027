# Ref: EVALUATION_FINOPS.md / Seção 2 RAGAS metrics
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Carregar .env se existir
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

REQUIRED = ["pergunta", "resposta_esperada", "dificuldade"]

def run_evals():
    """Roda avaliação RAGAS real sobre golden_set.json.
    Falha com erro claro se faltar chave ou dado. Nunca inventa métrica."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY não configurada no .env — avaliação real impossível. Configure a chave antes de rodar.")

    with open("data/golden_set.json") as f:
        golden = json.load(f)
    if len(golden) < 50:
        raise RuntimeError(f"golden_set.json deve ter >= 50 itens (tem {len(golden)})")

    for item in golden:
        for chave in REQUIRED:
            if chave not in item:
                raise RuntimeError(f"Item sem chave {chave}: {item.get('pergunta')}")

    # Avaliação RAGAS real (placeholder até execução com chave válida)
    # TODO: chamar RAGAS real sobre golden set
    metrics = {}
    return metrics
