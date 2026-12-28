# Contrato issue #12 — gateway LLM com allowlist por classe de dado.
# Intocável: alterar assert reprova a etapa. Sem chave real, sem rede:
# cliente injetável/mock prova o roteamento.
import os

import pytest

CHUNK_PUBLICO = {
    "content": "O estatuto define a assembleia geral anual da igreja.",
    "source": "estatuto_ipi.pdf", "page_number": 3, "data_class": "publica",
}
CHUNK_INTERNO = {
    "content": "O documento interno define a assembleia geral anual.",
    "source": "documento_admin_teste.pdf", "page_number": 1,
    "data_class": "interna",
}
PERGUNTA = "O que o estatuto define sobre assembleia geral?"


class ClienteMock:
    def __init__(self):
        self.chamadas = []

    def __call__(self, messages, model, api_key):
        self.chamadas.append({"messages": messages, "model": model})
        return {"content": "A assembleia geral anual é definida no estatuto [estatuto_ipi.pdf, p. 3].",
                "prompt_tokens": 120, "completion_tokens": 30}


@pytest.fixture
def gateway_ligado(monkeypatch):
    monkeypatch.setenv("GATEWAY_ENABLED", "true")
    monkeypatch.setenv("GROQ_API_KEY", "chave-de-teste-nao-real")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)


def test_allowlist_publica_groq_interna_sensivel_sem_rota():
    from app.generation.gateway import decidir_rota, RotaNegada
    rota = decidir_rota("publica", "openai/gpt-oss-20b")
    assert rota["provider"] == "groq" and rota["route"] == "gateway"
    for classe in ("interna", "sensivel"):
        with pytest.raises(RotaNegada):
            decidir_rota(classe, "openai/gpt-oss-20b")
    with pytest.raises(RotaNegada):  # modelo fora da allowlist
        decidir_rota("publica", "modelo-qualquer")
    with pytest.raises(RotaNegada):  # classe desconhecida falha fechada
        decidir_rota("desconhecida", "openai/gpt-oss-20b")


def test_publica_usa_gateway_com_cliente_injetado(gateway_ligado):
    from app.generation.generate import generate_answer
    mock = ClienteMock()
    r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                        gateway_client=mock)
    assert len(mock.chamadas) == 1
    assert mock.chamadas[0]["model"] == "openai/gpt-oss-20b"
    assert r["route"] == "gateway" and r["provider"] == "groq"
    assert r["prompt_tokens"] == 120 and r["completion_tokens"] == 30
    assert r["citations"]


@pytest.mark.parametrize("classe,chunk", [("interna", CHUNK_INTERNO),
                                          ("sensivel", CHUNK_INTERNO)])
def test_interna_sensivel_nunca_chama_externo(gateway_ligado, classe, chunk):
    """Falha fechada: com chave e gateway ligado, classe interna/sensível
    não sai do ambiente — cliente externo nem é chamado."""
    from app.generation.generate import generate_answer
    mock = ClienteMock()
    r = generate_answer(PERGUNTA, [chunk], data_class=classe,
                        gateway_client=mock)
    assert mock.chamadas == []
    assert r["route"] == "local" and r["provider"] == "local"


def test_sem_chave_ou_desligado_deterministico_e_padrao(monkeypatch):
    from app.generation.generate import generate_answer
    mock = ClienteMock()
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("GATEWAY_ENABLED", "true")
    r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                        gateway_client=mock)
    assert mock.chamadas == [] and r["route"] == "local"
    monkeypatch.setenv("GROQ_API_KEY", "chave-de-teste-nao-real")
    monkeypatch.delenv("GATEWAY_ENABLED", raising=False)
    r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                        gateway_client=mock)
    assert mock.chamadas == [] and r["route"] == "local"


def test_chave_antiga_openrouter_nao_dispara_externo(monkeypatch):
    """O caminho antigo (qualquer classe -> OpenRouter) não pode voltar:
    chave OpenRouter/OpenAI presente não gera chamada externa."""
    from app.generation.generate import generate_answer
    mock = ClienteMock()
    monkeypatch.setenv("OPENROUTER_API_KEY", "chave-antiga-teste")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GATEWAY_ENABLED", raising=False)
    r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                        gateway_client=mock)
    assert mock.chamadas == [] and r["route"] == "local"


def test_teto_de_tokens_do_gateway_bloqueia_antes_da_chamada(
        gateway_ligado, monkeypatch):
    from app.generation import gateway
    from app.generation.generate import generate_answer
    monkeypatch.setenv("GATEWAY_DAILY_TOKEN_LIMIT", "100")
    gateway.resetar_contador()
    mock = ClienteMock()  # cada chamada consome 150 tokens
    generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                    gateway_client=mock)
    r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                        gateway_client=mock)
    assert len(mock.chamadas) == 1  # segunda barrada antes de chamar
    assert r["route"] == "local"
    gateway.resetar_contador()


def test_custo_groq_free_declarado_zero():
    from app.finops.budget import calculate_cost
    assert calculate_cost(1000, 500, "openai/gpt-oss-20b") == 0.0
    assert calculate_cost(1000, 500, "openai/gpt-oss-120b") == 0.0


def test_chave_nao_aparece_em_log_nem_auditoria(gateway_ligado, caplog):
    from app.generation.generate import generate_answer
    mock = ClienteMock()
    with caplog.at_level("DEBUG"):
        r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], data_class="publica",
                            gateway_client=mock)
    assert "chave-de-teste-nao-real" not in caplog.text
    assert "chave-de-teste-nao-real" not in str(r)


def test_env_example_documenta_gateway_sem_chave_real():
    texto = open(".env.example", encoding="utf-8").read()
    assert "GATEWAY_ENABLED" in texto and "GROQ_API_KEY" in texto
    assert "OPENROUTER_API_KEY" not in texto


# --- Guardas ---
def test_guarda_deterministico_responde_sem_gateway(monkeypatch):
    from app.generation.generate import generate_answer
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    r = generate_answer(PERGUNTA, [CHUNK_PUBLICO], use_llm=False)
    assert r["citations"]


def test_guarda_recusa_sem_contexto():
    from app.generation.generate import generate_answer
    r = generate_answer(PERGUNTA, [])
    assert r["citations"] == []
