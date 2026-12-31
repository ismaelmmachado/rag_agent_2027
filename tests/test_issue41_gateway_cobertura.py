# Contrato issue #41 — cobertura do gateway >= 90% (etapa 5 da
# autoanalise). Intocavel apos publicado: alterar assert reprova a
# etapa. Na base master 38ca3c6 o gateway estava em 71% (52 stmts,
# 15 miss: 59-60, 71-85, 111-112, 114); estes testes fixam o
# comportamento dos caminhos descobertos e dos vizinhos de decisao:
# allowlist por classe, falha fechada, teto diario, erro de provedor,
# resposta vazia/malformada e auditoria sem conteudo. Sem chave real
# e sem rede: cliente injetado e requests.post sao sempre mock.
import pytest
import requests

MENSAGENS = [{"role": "user", "content": "pergunta publica de teste"}]
CHAVE_TESTE = "chave-de-teste-nao-real"


@pytest.fixture(autouse=True)
def _contador_zerado():
    from app.generation import gateway
    gateway.resetar_contador()
    yield
    gateway.resetar_contador()


@pytest.fixture
def gateway_ligado(monkeypatch):
    monkeypatch.setenv("GATEWAY_ENABLED", "true")
    monkeypatch.setenv("GROQ_API_KEY", CHAVE_TESTE)
    monkeypatch.delenv("GATEWAY_MODEL", raising=False)
    monkeypatch.delenv("GATEWAY_DAILY_TOKEN_LIMIT", raising=False)


class RespostaFalsa:
    def __init__(self, status_code=200, payload=None, json_erro=None):
        self.status_code = status_code
        self._payload = payload
        self._json_erro = json_erro

    def json(self):
        if self._json_erro is not None:
            raise self._json_erro
        return self._payload


def _post_falso(monkeypatch, resposta):
    """Substitui requests.post registrando a chamada; nenhuma rede."""
    chamadas = []

    def post(url, headers=None, json=None, timeout=None):
        chamadas.append({"url": url, "headers": headers,
                         "json": json, "timeout": timeout})
        if isinstance(resposta, Exception):
            raise resposta
        return resposta

    monkeypatch.setattr(requests, "post", post)
    return chamadas


def _payload(content="Resposta do provedor.", usage=None):
    dados = {"choices": [{"message": {"content": content}}]}
    if usage is not None:
        dados["usage"] = usage
    return dados


class ClienteContado:
    """Cliente injetado que conta chamadas e devolve resultado fixo."""

    _PADRAO = object()

    def __init__(self, resultado=_PADRAO, erro=None):
        self.chamadas = []
        self._resultado = resultado if resultado is not self._PADRAO else {
            "content": "Resposta injetada.",
            "prompt_tokens": 120, "completion_tokens": 30}
        self._erro = erro

    def __call__(self, messages, model, api_key):
        self.chamadas.append({"messages": messages, "model": model})
        if self._erro is not None:
            raise self._erro
        return self._resultado


# --- Cliente real Groq (_cliente_groq), com requests.post mock ---

def test_cliente_real_sucesso_payload_e_tokens(monkeypatch):
    from app.generation.gateway import _cliente_groq
    chamadas = _post_falso(monkeypatch, RespostaFalsa(payload=_payload(
        content="  Resposta com espacos.  ",
        usage={"prompt_tokens": 11, "completion_tokens": 7})))
    r = _cliente_groq(MENSAGENS, "openai/gpt-oss-20b", CHAVE_TESTE)
    assert r == {"content": "Resposta com espacos.",
                 "prompt_tokens": 11, "completion_tokens": 7}
    assert len(chamadas) == 1
    chamada = chamadas[0]
    assert chamada["url"].endswith("/openai/v1/chat/completions")
    assert chamada["headers"] == {"Authorization": f"Bearer {CHAVE_TESTE}"}
    assert chamada["json"] == {"model": "openai/gpt-oss-20b",
                               "messages": MENSAGENS, "max_tokens": 400}
    assert chamada["timeout"] == 60


@pytest.mark.parametrize("status", [401, 429, 500])
def test_cliente_real_status_de_erro_retorna_none(monkeypatch, status):
    """Provedor indisponivel/sem cota/sem autorizacao: None, para o
    chamador cair no fallback local em vez de propagar erro HTTP."""
    from app.generation.gateway import _cliente_groq
    _post_falso(monkeypatch, RespostaFalsa(status_code=status,
                                           payload={"error": "x"}))
    assert _cliente_groq(MENSAGENS, "openai/gpt-oss-20b",
                         CHAVE_TESTE) is None


@pytest.mark.parametrize("payload", [
    _payload(content=""),
    _payload(content=None),
    {"choices": [{"message": {}}], "usage": {"prompt_tokens": 3}},
])
def test_cliente_real_sem_conteudo_retorna_none(monkeypatch, payload):
    from app.generation.gateway import _cliente_groq
    _post_falso(monkeypatch, RespostaFalsa(payload=payload))
    assert _cliente_groq(MENSAGENS, "openai/gpt-oss-20b",
                         CHAVE_TESTE) is None


def test_cliente_real_sem_usage_tokens_zero(monkeypatch):
    from app.generation.gateway import _cliente_groq
    _post_falso(monkeypatch, RespostaFalsa(payload=_payload()))
    r = _cliente_groq(MENSAGENS, "openai/gpt-oss-20b", CHAVE_TESTE)
    assert r == {"content": "Resposta do provedor.",
                 "prompt_tokens": 0, "completion_tokens": 0}
    _post_falso(monkeypatch, RespostaFalsa(payload=_payload(
        usage={"prompt_tokens": 9})))
    r = _cliente_groq(MENSAGENS, "openai/gpt-oss-20b", CHAVE_TESTE)
    assert r["prompt_tokens"] == 9 and r["completion_tokens"] == 0


# --- chamar_gateway: erro/vazio/malformada viram fallback (None) ---

def test_excecao_do_provedor_fallback_sem_consumir_teto(
        gateway_ligado, monkeypatch):
    from app.generation.gateway import chamar_gateway
    monkeypatch.setenv("GATEWAY_DAILY_TOKEN_LIMIT", "150")
    quebrado = ClienteContado(erro=ConnectionError("sem rede"))
    assert chamar_gateway(MENSAGENS, "publica", client=quebrado) is None
    # Falha nao consumiu teto: a chamada boa seguinte ainda sai...
    bom = ClienteContado()
    r = chamar_gateway(MENSAGENS, "publica", client=bom)
    assert r is not None and len(bom.chamadas) == 1
    # ...e o consumo dela (150) fecha o teto para a proxima.
    assert chamar_gateway(MENSAGENS, "publica", client=bom) is None
    assert len(bom.chamadas) == 1


@pytest.mark.parametrize("resultado", [
    None, {}, {"content": ""}, {"content": None},
    {"prompt_tokens": 10, "completion_tokens": 5},
])
def test_resultado_vazio_do_cliente_fallback(gateway_ligado, resultado):
    from app.generation.gateway import chamar_gateway
    cliente = ClienteContado(resultado=resultado)
    assert chamar_gateway(MENSAGENS, "publica", client=cliente) is None
    assert len(cliente.chamadas) == 1  # chamou, mas nao aceitou vazio


@pytest.mark.parametrize("resposta", [
    RespostaFalsa(payload={"sem": "choices"}),
    RespostaFalsa(payload={"choices": []}),
    RespostaFalsa(json_erro=ValueError("json quebrado")),
    ConnectionError("provedor fora do ar"),
])
def test_resposta_malformada_do_provedor_fallback(
        gateway_ligado, monkeypatch, resposta):
    """Sem client injetado, o caminho real (mockado) malformado nao
    pode derrubar a geracao: chamar_gateway devolve None."""
    from app.generation.gateway import chamar_gateway
    chamadas = _post_falso(monkeypatch, resposta)
    assert chamar_gateway(MENSAGENS, "publica") is None
    assert len(chamadas) == 1


def test_resposta_so_espacos_fallback(gateway_ligado, monkeypatch):
    from app.generation.gateway import chamar_gateway
    _post_falso(monkeypatch, RespostaFalsa(payload=_payload(
        content="   ", usage={"prompt_tokens": 4,
                              "completion_tokens": 1})))
    assert chamar_gateway(MENSAGENS, "publica") is None


def test_status_de_erro_via_chamar_gateway_fallback(
        gateway_ligado, monkeypatch):
    from app.generation.gateway import chamar_gateway
    _post_falso(monkeypatch, RespostaFalsa(status_code=429,
                                           payload={"error": "cota"}))
    assert chamar_gateway(MENSAGENS, "publica") is None


# --- Teto diario ---

@pytest.mark.parametrize("limite", ["abc", "10.5", ""])
def test_teto_invalido_no_ambiente_usa_padrao(
        gateway_ligado, monkeypatch, limite):
    """Valor invalido nao derruba nem libera geral: volta ao teto
    padrao declarado e a chamada permitida continua saindo."""
    from app.generation import gateway
    monkeypatch.setenv("GATEWAY_DAILY_TOKEN_LIMIT", limite)
    assert gateway._teto_tokens() == gateway.TETO_PADRAO_TOKENS_DIA
    cliente = ClienteContado()
    r = gateway.chamar_gateway(MENSAGENS, "publica", client=cliente)
    assert r is not None and len(cliente.chamadas) == 1


@pytest.mark.parametrize("limite", ["0", "-5"])
def test_teto_zero_ou_negativo_bloqueia_antes_da_chamada(
        gateway_ligado, monkeypatch, limite):
    from app.generation.gateway import chamar_gateway
    monkeypatch.setenv("GATEWAY_DAILY_TOKEN_LIMIT", limite)
    cliente = ClienteContado()
    assert chamar_gateway(MENSAGENS, "publica", client=cliente) is None
    assert cliente.chamadas == []


# --- Allowlist, modelo do ambiente e falha fechada ---

def test_modelo_alternativo_da_allowlist(gateway_ligado, monkeypatch):
    from app.generation.gateway import chamar_gateway, decidir_rota
    rota = decidir_rota("publica", "openai/gpt-oss-120b")
    assert rota == {"provider": "groq", "route": "gateway",
                    "model": "openai/gpt-oss-120b",
                    "data_class": "publica"}
    monkeypatch.setenv("GATEWAY_MODEL", "openai/gpt-oss-120b")
    cliente = ClienteContado()
    r = chamar_gateway(MENSAGENS, "publica", client=cliente)
    assert cliente.chamadas[0]["model"] == "openai/gpt-oss-120b"
    assert r["model"] == "openai/gpt-oss-120b"
    assert r["provider"] == "groq" and r["route"] == "gateway"
    assert r["data_class"] == "publica"


def test_modelo_fora_da_allowlist_no_ambiente_nunca_chama(
        gateway_ligado, monkeypatch):
    from app.generation.gateway import chamar_gateway
    monkeypatch.setenv("GATEWAY_MODEL", "modelo-qualquer")
    cliente = ClienteContado()
    assert chamar_gateway(MENSAGENS, "publica", client=cliente) is None
    assert cliente.chamadas == []


@pytest.mark.parametrize("classe", ["interna", "sensivel",
                                    "desconhecida", ""])
def test_classe_sem_rota_falha_fechada_direto_no_gateway(
        gateway_ligado, classe):
    from app.generation.gateway import chamar_gateway
    cliente = ClienteContado()
    assert chamar_gateway(MENSAGENS, classe, client=cliente) is None
    assert cliente.chamadas == []


@pytest.mark.parametrize("enabled,chave,esperado", [
    ("true", CHAVE_TESTE, True),
    ("TRUE", CHAVE_TESTE, True),
    ("True", CHAVE_TESTE, True),
    ("1", CHAVE_TESTE, False),
    ("yes", CHAVE_TESTE, False),
    ("", CHAVE_TESTE, False),
    ("true", "", False),
    ("true", None, False),
    (None, CHAVE_TESTE, False),
])
def test_gateway_configurado_exige_opt_in_e_chave(
        monkeypatch, enabled, chave, esperado):
    from app.generation.gateway import gateway_configurado
    if enabled is None:
        monkeypatch.delenv("GATEWAY_ENABLED", raising=False)
    else:
        monkeypatch.setenv("GATEWAY_ENABLED", enabled)
    if chave is None:
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
    else:
        monkeypatch.setenv("GROQ_API_KEY", chave)
    assert gateway_configurado() is esperado


# --- Integracao: fallback local e auditoria sem conteudo ---

def test_erro_do_provedor_cai_para_fallback_local_com_citacao(
        gateway_ligado):
    from app.generation.generate import generate_answer
    chunk = {"content": "O estatuto define a assembleia geral anual "
                        "da igreja.",
             "source": "estatuto_ipi.pdf", "page_number": 3,
             "data_class": "publica"}
    quebrado = ClienteContado(erro=TimeoutError("provedor lento"))
    r = generate_answer("O que o estatuto define sobre assembleia geral?",
                        [chunk], data_class="publica",
                        gateway_client=quebrado)
    assert r["route"] == "local" and r["provider"] == "local"
    assert r["citations"] == [{"source": "estatuto_ipi.pdf",
                               "page_number": 3}]
    assert CHAVE_TESTE not in str(r)


def test_auditoria_da_rota_gateway_sem_conteudo(
        gateway_ligado, monkeypatch):
    """Ponta a ponta: /query publico com gateway mockado registra na
    auditoria rota/provedor/modelo/tokens reais, sem conteudo de
    chunk, sem pergunta crua e sem chave."""
    from fastapi.testclient import TestClient
    from app.main import app
    _post_falso(monkeypatch, RespostaFalsa(payload=_payload(
        content="A igreja foi organizada em Sao Paulo "
                "[estatuto_ipi.pdf].",
        usage={"prompt_tokens": 111, "completion_tokens": 22})))
    pergunta = ("Em que cidade e em que ano a Igreja Presbiteriana "
                "Independente do Brasil foi organizada?")
    with TestClient(app) as client:
        resp = client.post("/query", json={"question": pergunta,
                                           "user_token": "tok_viewer"})
        assert resp.status_code == 200, resp.text
        corpo = resp.json()
        assert corpo["answer"].startswith("A igreja foi organizada")
        aud_resp = client.get(f"/audit/{corpo['request_id']}",
                              headers={"X-User-Token": "tok_viewer"})
        assert aud_resp.status_code == 200, aud_resp.text
        aud = aud_resp.json()
    assert aud["route"] == "gateway" and aud["provider"] == "groq"
    assert aud["model"] == "openai/gpt-oss-20b"
    assert aud["data_class"] == "publica"
    assert aud["prompt_tokens"] == 111 and aud["completion_tokens"] == 22
    assert aud["chunks"], "auditoria sem chunks usados"
    for chunk in aud["chunks"]:
        assert "content" not in chunk, "conteudo bruto na auditoria"
    assert pergunta not in str(aud), "pergunta crua vazou na auditoria"
    assert CHAVE_TESTE not in str(aud), "chave vazou na auditoria"
