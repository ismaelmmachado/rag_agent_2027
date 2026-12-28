# Ref: issue #12 — política de roteamento do gateway LLM.
# A classe do dado decide a rota: tier gratuito (Groq) só para classe
# pública/sintética dentro da cota oficial; interna/sensível não têm
# rota externa e falham fechadas antes de qualquer chamada — provedor
# indisponível ou chave presente nunca rebaixa a proteção do dado.
# Sem configuração explícita e chave no ambiente, nada sai daqui:
# o gerador determinístico local continua sendo o padrão.
import os

# Allowlist por classe. Classe sem entrada = nenhuma rota externa.
ALLOWLIST = {
    "publica": {
        "provider": "groq",
        "route": "gateway",
        "models": ("openai/gpt-oss-20b", "openai/gpt-oss-120b"),
    },
}
MODELO_PADRAO = "openai/gpt-oss-20b"
# Cota oficial do tier gratuito Groq (pesquisa 2026-12-27): 200 mil
# tokens/dia por modelo. Teto local configurável, nunca acima disso
# por padrão; confirmar limites reais na tela Limits da conta.
TETO_PADRAO_TOKENS_DIA = 200_000

_tokens_hoje = 0


class RotaNegada(Exception):
    """Rota externa negada pela política: falha fechada, sem chamada."""


def decidir_rota(data_class: str, model: str) -> dict:
    """Decide a rota externa permitida para a classe, ou nega.

    Interna, sensível, classe desconhecida ou modelo fora da
    allowlist: RotaNegada antes de qualquer chamada de rede.
    """
    entrada = ALLOWLIST.get(data_class)
    if entrada is None:
        raise RotaNegada(
            f"classe {data_class!r} sem rota externa permitida")
    if model not in entrada["models"]:
        raise RotaNegada(
            f"modelo {model!r} fora da allowlist da classe {data_class!r}")
    return {"provider": entrada["provider"], "route": entrada["route"],
            "model": model, "data_class": data_class}


def gateway_configurado() -> bool:
    """Gateway só liga com opt-in explícito E chave no ambiente.
    Chave sozinha (ou de outro provedor) nunca dispara chamada."""
    return (os.getenv("GATEWAY_ENABLED", "").lower() == "true"
            and bool(os.getenv("GROQ_API_KEY")))


def _teto_tokens() -> int:
    try:
        return int(os.getenv("GATEWAY_DAILY_TOKEN_LIMIT",
                             TETO_PADRAO_TOKENS_DIA))
    except ValueError:
        return TETO_PADRAO_TOKENS_DIA


def resetar_contador() -> None:
    global _tokens_hoje
    _tokens_hoje = 0


def _cliente_groq(messages, model, api_key):
    """Cliente real Groq (API compatível OpenAI). Só é chamado com
    gateway configurado e rota permitida; testes injetam mock."""
    import requests
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model, "messages": messages, "max_tokens": 400},
        timeout=60,
    )
    if resp.status_code != 200:
        return None
    dados = resp.json()
    content = dados["choices"][0]["message"].get("content")
    if not content:
        return None
    uso = dados.get("usage") or {}
    return {"content": content.strip(),
            "prompt_tokens": uso.get("prompt_tokens", 0),
            "completion_tokens": uso.get("completion_tokens", 0)}


def chamar_gateway(messages, data_class: str, client=None) -> dict | None:
    """Chama o gateway se — e somente se — a política permitir.

    Retorna None (fallback local) quando: gateway não configurado,
    rota negada para a classe/modelo, teto diário atingido ou
    provedor indisponível. Nunca chama rede com rota negada e nunca
    registra a chave.
    """
    global _tokens_hoje
    if not gateway_configurado():
        return None
    model = os.getenv("GATEWAY_MODEL", MODELO_PADRAO)
    try:
        rota = decidir_rota(data_class, model)
    except RotaNegada:
        return None
    if _tokens_hoje >= _teto_tokens():
        return None
    cliente = client or _cliente_groq
    try:
        resultado = cliente(messages, model, os.getenv("GROQ_API_KEY"))
    except Exception:
        return None
    if not resultado or not resultado.get("content"):
        return None
    _tokens_hoje += (resultado.get("prompt_tokens", 0)
                     + resultado.get("completion_tokens", 0))
    return {**resultado, "model": model, "provider": rota["provider"],
            "route": rota["route"], "data_class": data_class}
