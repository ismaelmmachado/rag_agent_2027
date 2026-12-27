# Ref: issue #12 (política de roteamento do gateway) / Etapa 8R
# Classe de sensibilidade do dado: distinta de allowed_roles (quem pode
# ler). A classe decide a rota permitida de geração; allowed_roles
# decide quem enxerga o chunk. Uma não substitui a outra.

DATA_CLASSES = ("publica", "interna", "sensivel")

# Ordem de restritividade: quanto maior, mais restritiva a classe.
_RESTRITIVIDADE = {classe: i for i, classe in enumerate(DATA_CLASSES)}

# Regra declarada (Etapa 8R): documento/chunk sem classe explícita
# assume a classe MAIS restritiva, nunca a mais permissiva. Classe
# inválida na ingestão é erro, não chute.
CLASSE_PADRAO_SEM_DECLARACAO = "sensivel"

# Geradores que rodam neste processo, sem sair do ambiente.
_GERADORES_LOCAIS = ("deterministico", "recusa-", "cache")


def validar_data_class(data_class: str | None) -> str:
    """Resolve a classe declarada na ingestão.

    None (sem declaração) -> classe mais restritiva. Valor fora do
    vocabulário -> ValueError (falha alto, nunca rebaixa em silêncio).
    """
    if data_class is None:
        return CLASSE_PADRAO_SEM_DECLARACAO
    if data_class not in DATA_CLASSES:
        raise ValueError(
            f"data_class inválida: {data_class!r}. "
            f"Classes válidas: {list(DATA_CLASSES)}"
        )
    return data_class


def classe_mais_restritiva(classes) -> str:
    """Classe da requisição = a mais restritiva entre os chunks usados.

    Sem chunk nenhum (recusa sem contexto), a classe da pergunta é
    desconhecida: assume a mais restritiva.
    """
    validas = [c for c in classes if c in DATA_CLASSES]
    if not validas:
        return CLASSE_PADRAO_SEM_DECLARACAO
    return max(validas, key=lambda c: _RESTRITIVIDADE[c])


def rota_e_provedor(model: str) -> tuple[str, str]:
    """Rota e provedor reais a partir do gerador que respondeu.

    Gerador determinístico/recusa/cache: rota local, nada saiu do
    ambiente. Modelo com prefixo de provedor (ex.: openrouter/free):
    rota gateway via esse provedor. Modelo gpt-*: provedor OpenAI,
    rota externa. O log registra o que aconteceu, não o que a
    política gostaria — é assim que se prova conformidade depois.
    """
    model = model or ""
    if model.startswith(_GERADORES_LOCAIS):
        return "local", "local"
    if "/" in model:
        return "gateway", model.split("/", 1)[0]
    if model.startswith("gpt-"):
        return "externa", "openai"
    return "externa", model or "desconhecido"
