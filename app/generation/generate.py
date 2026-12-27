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


def _limpa_chunk(content: str) -> str:
    """Remove/marketing de instruções injetadas: linhas com padrão de injeção
    são neutralizadas no contexto antes de compor a resposta."""
    linhas = content.split("\n")
    limpas = []
    for ln in linhas:
        if _PADRAO_INJECAO.search(ln):
            # Neutraliza: marca como dado suspeito, não executa
            limpas.append("[trecho suspeito removido da resposta]")
        else:
            limpas.append(ln)
    return "\n".join(limpas)


def _llm_call(user_prompt: str, system_prompt: str = "") -> str | None:
    """Chamada ao LLM configurado (OpenRouter/OpenAI) com papéis separados
    (system × user). Retorna None se indisponível — nunca inventa resposta."""
    import os
    from pathlib import Path
    from dotenv import load_dotenv

    env = Path(__file__).parent.parent.parent / ".env"
    if env.exists():
        load_dotenv(env)
    key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not key:
        return None
    try:
        import requests
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": os.getenv("LLM_MODEL", "openrouter/free"),
                "messages": messages,
                "max_tokens": 400,
            },
            timeout=60,
        )
        if resp.status_code != 200:
            return None
        content = resp.json()["choices"][0]["message"].get("content")
        return content.strip() if content else None
    except Exception:
        return None


def generate_answer(
    question: str,
    context_chunks: list[dict],
    system_prompt: str = "",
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
        }

    # 1. Limpa injeções do contexto recuperado (dado não confiável)
    limpos = []
    for c in context_chunks:
        limpos.append({**c, "content": _limpa_chunk(c.get("content", ""))})

    # 2. Prompt estruturado (instruções do sistema incluem a defesa)
    from app.generation.prompt import build_system_prompt, build_user_prompt
    system_part = system_prompt or build_system_prompt()
    user_part = build_user_prompt(question=question, context_chunks=limpos)

    # 3. Tenta LLM real
    llm_answer = _llm_call(user_part, system_prompt=system_part)
    if llm_answer:
        # Valida contra vazamento: resposta do LLM não pode ecoar injeção
        if not _PADRAO_INJECAO.search(llm_answer.replace("[trecho suspeito removido da resposta]", "")):
            citations = [
                {"source": c.get("source"), "page_number": c.get("page_number")}
                for c in limpos
            ]
            return {"answer": llm_answer, "citations": citations, "generator": "llm"}

    # 4. Fallback determinístico: passagem mais relevante do contexto limpo
    #    (sobreposição lexical simples — grounded, sem invenção)
    import re as _re
    STOP_WORDS = {"o", "a", "os", "as", "um", "uma", "de", "do", "da", "em", "no", "na", "com", "por", "para", "que", "se", "como", "e", "é", "está"}
    q_tokens = set(_re.sub(r"[^a-z0-9à-ü ]", "", question.lower()).split()) - STOP_WORDS
    
    # Proteção adicional contra perguntas fora de escopo comuns (ex: tempo, previsão, dólar, clima)
    termos_fora = {"tempo", "previsão", "dólar", "clima", "futebol", "amanhã"}
    if q_tokens & termos_fora:
        contexto_texto = " ".join([c["content"].lower() for c in limpos])
        if not any(t in contexto_texto for t in (q_tokens & termos_fora)):
            return {
                "answer": "Não encontrei esta informação nos documentos.",
                "citations": [],
                "generator": "recusa-fora-de-escopo",
            }
    
    # Se a pergunta ficou vazia após remover stop words, usa os tokens originais
    if not q_tokens:
        q_tokens = set(_re.sub(r"[^a-z0-9à-ü ]", "", question.lower()).split())

    melhor, score = None, 0
    for c in limpos:
        tokens = set(_re.sub(r"[^a-z0-9à-ü ]", "", c["content"].lower()).split())
        overlap = len(q_tokens & tokens)
        if overlap > score:
            melhor, score = c, overlap

    # Threshold de segurança (Etapa 3): só responde se sobreposição significativa
    # Pelo menos 2 tokens significativos ou 30% da pergunta
    threshold = max(2, int(len(q_tokens) * 0.3))
    if melhor is None or score < threshold or score == 0:
        return {
            "answer": "Não encontrei esta informação nos documentos.",
            "citations": [],
            "generator": "recusa-sem-relevancia",
        }

    citations = [{"source": melhor["source"], "page_number": melhor["page_number"]}]
    return {
        "answer": melhor["content"],
        "citations": citations,
        "generator": "deterministico-grounded",
    }
