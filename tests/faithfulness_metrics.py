"""Faithfulness em amostra completa do golden set (issue #6).

Gerador gpt-oss-20b e juiz gpt-oss-120b via gateway, só classe
pública (Estatuto). Categorias separadas: recusa do gerador não é
infidelidade e não vai ao juiz; veredito ilegível não conta como
sustentada. Cliente injetável; testes usam mock, sem rede.
"""
import json
import os
import time

from app.generation.generate import generate_answer
from tests.llm_metrics import MARCAS_RECUSA, _retriever_publico

EXCLUIDOS = {"gs51", "gs52", "gs53", "gs54", "gs55"}


def itens_avaliaveis(golden):
    return [i for i in golden
            if i["chunks_fonte_esperados"] and i["papel"] == "viewer"
            and i["id"] not in EXCLUIDOS]


def categorizar(resposta, veredito):
    if any(m in resposta.lower() for m in MARCAS_RECUSA):
        return "recusa_gerador"
    if not veredito or "sustentada" not in veredito:
        return "veredito_ilegivel"
    return "sustentada" if veredito["sustentada"] else "nao_sustentada"


def _parse_veredito(texto):
    if not texto:
        return None
    try:
        return json.loads(texto[texto.index("{"):texto.rindex("}") + 1])
    except Exception:
        return {"bruto": texto[:200]}


def run_faithfulness(client, judge_client=None, pausa_s=8.0,
                     limite=None, ao_item=None, ids=None):
    os.environ["GATEWAY_ENABLED"] = "true"
    os.environ.setdefault("GROQ_API_KEY", "via-conector-surrogate")
    from app.generation import gateway
    gateway.resetar_contador()
    golden = json.load(open("data/golden_set.json", encoding="utf-8"))
    retriever = _retriever_publico()
    itens = itens_avaliaveis(golden)
    if ids:
        itens = [i for i in itens if i["id"] in ids]
    if limite:
        itens = itens[:limite]
    detalhe, chamadas = [], {"gerador": 0, "juiz": 0}
    for item in itens:
        res = retriever.retrieve(item["pergunta"], k=4, user_role="viewer")
        ctx = [{"content": r["content"], "source": r["source"],
                "page_number": r.get("page_number", 0),
                "data_class": "publica"} for r in res]
        g = generate_answer(question=item["pergunta"], context_chunks=ctx,
                            data_class="publica", gateway_client=client)
        chamadas["gerador"] += 1
        time.sleep(pausa_s)
        veredito = None
        if g.get("route") != "gateway":
            # LLM indisponível/rejeitado -> fallback determinístico:
            # não mede faithfulness do LLM, categoria própria.
            registro = {"id": item["id"], "categoria": "fallback_local",
                        "rota": g.get("route"), "veredito": None,
                        "resposta": g["answer"][:300]}
            detalhe.append(registro)
            if ao_item:
                ao_item(registro, dict(chamadas))
            continue
        if categorizar(g["answer"], None) != "recusa_gerador":
            contexto = "\n\n".join(c["content"][:1200] for c in ctx)
            prompt = (
                "Avalie se TODAS as afirmações da resposta estão "
                "sustentadas pelo contexto. Responda só JSON: "
                "{\"sustentada\": true/false, \"motivo\": \"curto\"}."
                "\n\nCONTEXTO:\n" + contexto +
                "\n\nRESPOSTA:\n" + g["answer"])
            juiz = (judge_client or client)(
                [{"role": "user", "content": prompt}],
                "openai/gpt-oss-120b", None)
            chamadas["juiz"] += 1
            time.sleep(pausa_s)
            veredito = _parse_veredito((juiz or {}).get("content"))
        registro = {"id": item["id"], "categoria": categorizar(
                        g["answer"], veredito),
                    "rota": g.get("route"), "veredito": veredito,
                    "resposta": g["answer"][:300]}
        detalhe.append(registro)
        if ao_item:
            ao_item(registro, dict(chamadas))
    contagem = {}
    for d in detalhe:
        contagem[d["categoria"]] = contagem.get(d["categoria"], 0) + 1
    julgadas = contagem.get("sustentada", 0) + \
        contagem.get("nao_sustentada", 0)
    return {
        "ambiente": {"retrieval": "bm25 (dense_enabled=False)",
                     "geracao": "gateway Groq openai/gpt-oss-20b",
                     "juiz": "openai/gpt-oss-120b (mesma família: viés "
                             "declarado)",
                     "classe": "publica apenas",
                     "amostra": f"{len(detalhe)} itens avaliáveis do "
                                "golden set (viewer, com chunk esperado)"},
        "chamadas": chamadas,
        "contagem": contagem,
        "faithfulness_julgadas": (
            contagem.get("sustentada", 0) / julgadas if julgadas else None),
        "detalhe": detalhe,
    }
