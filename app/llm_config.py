# Ref: EVALUATION_FINOPS.md / Model Tiering
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Modelo free router do OpenRouter
DEFAULT_MODEL = os.getenv("LLM_MODEL", "openrouter/free")

def get_llm_client():
    """Retorna cliente LLM configurado para o modelo free router."""
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Sem chave OPENROUTER_API_KEY ou OPENAI_API_KEY no .env")
    try:
        import openrouter
        client = openrouter.OpenRouter(api_key=api_key)
        return client, "openrouter", DEFAULT_MODEL
    except Exception as e:
        raise RuntimeError(f"Falha ao criar cliente OpenRouter: {str(e)[:100]}")
