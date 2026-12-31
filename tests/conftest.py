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
    # Issue #35: modo de retrieval do ambiente de quem roda não pode
    # mudar a suíte nem disparar download de modelo em teste.
    monkeypatch.delenv("RAG_RETRIEVAL_MODE", raising=False)
    monkeypatch.delenv("RAG_EMBED_TIMEOUT_S", raising=False)
