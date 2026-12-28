# Isolamento da suíte (Etapa 10R): os testes não dependem do ambiente
# de quem roda. Seguir o README (carregar o .env de exemplo) não pode
# quebrar a suíte, e chave de LLM presente não muda a geração medida.
import pytest


@pytest.fixture(autouse=True)
def _ambiente_deterministico(monkeypatch):
    monkeypatch.setenv("APP_TOKENS", "tok_viewer:viewer,tok_admin:admin,tok_test:viewer")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GATEWAY_ENABLED", raising=False)
