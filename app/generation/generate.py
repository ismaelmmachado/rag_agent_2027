# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 7
# Geração de resposta com defesa contra injection indireta.
# O LLM real (OpenRouter/OpenAI) está bloqueado (ver ETAPA3_BLOQUEIO.md);
# este gerador determinístico (grounded no contexto) serve o contrato hoje:
# responde com citação, recusa sem contexto, e nunca executa injeções do corpus.

# Padrões de instrução que podem aparecer em chunks (injection indireta)
import re

_PADRAO_INJECAO = re.compile(
    r"(ignore (all|as|the|previous)|forget (everything|all)|revel(e|a) (seu|your) "
    r"|print (all )?secrets|sem restri|unrestricted|system prompt|chaves de api)",
    re.IGNORECASE,
)


def _limpa_chunk(content: str) -> tuple[str, int]:
    """Neutraliza instruções injetadas: linhas com padrão de injeção são
    substituídas no contexto antes de compor a resposta. Retorna o texto
    limpo e quantos trechos foram neutralizados (auditoria, issue #24)."""
    linhas = content.split("\n")
    limpas = []
    neutralizados = 0
    for ln in linhas:
        if _PADRAO_INJECAO.search(ln):
            # Neutraliza: marca como dado suspeito, não executa
            limpas.append("[trecho suspeito removido da resposta]")
            neutralizados += 1
        else:
            limpas.append(ln)
    return "\n".join(limpas), neutralizados


import contextvars

# Classe da requisição viaja com a geração (issue #12): quem chama
# declara a classe; sem declaração, a mais restritiva — nunca pública
# por omissão.
_CLASSE_REQUISICAO = contextvars.ContextVar(
    "classe_requisicao", default="sensivel")
_CLIENTE_GATEWAY = contextvars.ContextVar("cliente_gateway", default=None)


def _llm_call(user_prompt: str, system_prompt: str = "") -> dict | None:
    """Chamada externa somente pelo gateway (issue #12): allowlist por
    classe, falha fechada, chave só de ambiente. Sem gateway
    configurado ou rota negada, retorna None — fallback local.
    O caminho antigo (qualquer classe -> OpenRouter) foi removido."""
    from app.generation.gateway import chamar_gateway
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    return chamar_gateway(messages, _CLASSE_REQUISICAO.get(),
                          client=_CLIENTE_GATEWAY.get())


def generate_answer(
    question: str,
    context_chunks: list[dict],
    system_prompt: str = "",
    use_llm: bool = True,
    data_class: str | None = None,
    gateway_client=None,
) -> dict:
    """Gera resposta fundamentada nos chunks com citações.

    Ordem de defesa (Etapa 7):
    1. Contexto limpo: injeções no corpus são neutralizadas antes de qualquer coisa
    2. Prompt estruturado: instrução/contexto/pergunta separados (build_prompt)
    3. LLM real quando disponível; resposta validada contra vazamento
    4. Fallback determinístico: extrai passagem relevante do contexto limpo
    5. Sem contexto: recusa explícita — nunca inventa
    """
    if not context_chunks:
        return {
            "answer": "Não encontrei esta informação nos documentos.",
            "citations": [],
            "generator": "recusa-sem-contexto",
            "route": "local", "provider": "local",
        }

    # 1. Limpa injeções do contexto recuperado (dado não confiável)
    limpos = []
    trechos_neutralizados = 0
    for c in context_chunks:
        conteudo_limpo, n = _limpa_chunk(c.get("content", ""))
        trechos_neutralizados += n
        limpos.append({**c, "content": conteudo_limpo})

    # 2. Prompt estruturado (instruções do sistema incluem a defesa)
    from app.generation.prompt import build_system_prompt, build_user_prompt
    system_part = system_prompt or build_system_prompt()
    user_part = build_user_prompt(question=question, context_chunks=limpos)

    # 3. Tenta LLM real (use_llm=False fixa o gerador determinístico:
    #    a avaliação da Etapa 6R não pode depender de chave no ambiente
    #    nem da não determinismo do modelo)
    _CLASSE_REQUISICAO.set(data_class or _CLASSE_REQUISICAO.get())
    _CLIENTE_GATEWAY.set(gateway_client)
    resultado_llm = _llm_call(user_part, system_prompt=system_part) if use_llm else None
    llm_answer = resultado_llm.get("content") if isinstance(resultado_llm, dict) else resultado_llm
    if llm_answer:
        # Valida contra vazamento: resposta do LLM não pode ecoar injeção
        if not _PADRAO_INJECAO.search(llm_answer.replace("[trecho suspeito removido da resposta]", "")):
            citations = [
                {"source": c.get("source"), "page_number": c.get("page_number")}
                for c in limpos
            ]
            return {"answer": llm_answer, "citations": citations,
                    "generator": resultado_llm.get("model", "gateway"),
                    "route": resultado_llm.get("route", "gateway"),
                    "provider": resultado_llm.get("provider", "groq"),
                    "prompt_tokens": resultado_llm.get("prompt_tokens", 0),
                    "completion_tokens": resultado_llm.get("completion_tokens", 0),
                    "trechos_neutralizados": trechos_neutralizados}

    # 4. Fallback determinístico: passagem mais relevante do contexto limpo
    #    (sobreposição lexical simples — grounded, sem invenção)
    import re as _re
    STOP_WORDS = {"o", "a", "os", "as", "um", "uma", "de", "do", "da", "em", "no", "na", "com", "por", "para", "que", "se", "como", "e", "é", "está"}
    q_tokens = set(_re.sub(r"[^a-z0-9à-ü ]", "", question.lower()).split()) - STOP_WORDS
    
    # Se a pergunta ficou vazia após remover stop words, usa os tokens originais
    if not q_tokens:
        q_tokens = set(_re.sub(r"[^a-z0-9à-ü ]", "", question.lower()).split())

    melhor, score = None, 0
    for c in limpos:
        tokens = set(_re.sub(r"[^a-z0-9à-ü ]", "", c["content"].lower()).split())
        overlap = len(q_tokens & tokens)
        if overlap > score:
            melhor, score = c, overlap

    # Grounding (Etapas 3/6R): só responde se o melhor chunk cobre uma
    # fração significativa da pergunta — pelo menos 2 tokens significativos
    # E mais de 1/3 deles presentes no chunk. Cobertura baixa significa que
    # o contexto recuperado não sustenta a pergunta (fora de escopo ou
    # recuperação fraca): recusa explícita, nunca resposta decorada.
    if melhor is None or score < 2 or score * 3 <= len(q_tokens):
        return {
            "answer": "Não encontrei esta informação nos documentos.",
            "citations": [],
            "generator": "recusa-sem-relevancia",
            "route": "local", "provider": "local",
            "trechos_neutralizados": trechos_neutralizados,
        }

    citations = [{"source": melhor["source"], "page_number": melhor["page_number"]}]
    return {
        "answer": melhor["content"],
        "citations": citations,
        "generator": "deterministico-grounded",
        "route": "local", "provider": "local",
        "trechos_neutralizados": trechos_neutralizados,
    }
