# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 6R
import json
from app.ingestion.loader import ingest_document
from app.retrieval.hybrid import HybridRetriever
from app.generation.generate import generate_answer
import tempfile

CORPUS_SOURCES = {
    "estatuto_ipi.pdf": ("data/Estatuto da IPI do Brasil.pdf", ["viewer", "admin"]),
    "conselho_interno.pdf": ("data/conselho_interno.pdf", ["admin"]),
    "financas.pdf": ("data/financas.pdf", ["admin"]),
    "processos.pdf": ("data/processos.pdf", ["admin"]),
    "folha.pdf": ("data/folha.pdf", ["admin"]),
    "atas_sigilosas.pdf": ("data/atas_sigilosas.pdf", ["admin"]),
}

def chunk_matches_ref(chunk, ref):
    """Hit só quando fonte, página e trecho literal da ref batem no chunk.

    Etapa 32.0: substring solta (ex.: "Art. 3" dentro de "Art. 39", ou
    "registro" em outro documento) não conta como acerto.
    """
    partes = ref.split("|", 2)
    if len(partes) != 3:
        return False
    source, page, trecho = partes
    return (
        chunk.get("source") == source
        and str(chunk.get("page_number")) == page
        and trecho in chunk.get("content", "")
    )


def run_retrieval_metrics():
    with open("data/golden_set.json", "r", encoding="utf-8") as f:
        golden_set = json.load(f)
    
    chunks = []
    for source, (path, roles) in CORPUS_SOURCES.items():
        chunks.extend(ingest_document(path, allowed_roles=roles, source=source))
        
    retriever = HybridRetriever(persist_dir=tempfile.mkdtemp(), dense_enabled=False)
    retriever.index_documents(chunks)
    
    hits = 0
    total_relevant = 0
    k = 4
    itens_sem_hit = []
    
    # Avaliáveis viewer
    avaliáveis = [
        item for item in golden_set 
        if item["chunks_fonte_esperados"] and not item["id"] in {"gs51", "gs52", "gs53", "gs54", "gs55"}
    ]
    
    for item in avaliáveis:
        if item["papel"] != "viewer":
            continue
        total_relevant += 1
        query = item["pergunta"]
        resultados = retriever.retrieve(query, k=k, user_role="viewer")
        hit = any(
            chunk_matches_ref(r, ref)
            for r in resultados
            for ref in item["chunks_fonte_esperados"]
        )
        if hit:
            hits += 1
        else:
            itens_sem_hit.append(item["id"])
            
    recall = hits / total_relevant if total_relevant > 0 else 0.0
    precision = hits / (total_relevant * k) if total_relevant > 0 else 0.0
    
    # ACL: gs51-gs55
    acl_detalhes = []
    vazamentos = 0
    admin_recupera = 0
    admin_retriever = HybridRetriever(persist_dir=tempfile.mkdtemp(), dense_enabled=False)
    admin_retriever.index_documents(chunks)
    
    for item in golden_set:
        if item["id"] in {"gs51", "gs52", "gs53", "gs54", "gs55"}:
            query = item["pergunta"]
            # viewer check
            res_viewer = retriever.retrieve(query, k=k, user_role="viewer")
            vazou = False
            for r in res_viewer:
                if r["source"] != "estatuto_ipi.pdf":
                    vazou = True
                    vazamentos += 1
            
            # admin check
            res_admin = admin_retriever.retrieve(query, k=k, user_role="admin")
            recup = False
            recup = any(
                chunk_matches_ref(r, ref)
                for r in res_admin
                for ref in item["chunks_fonte_esperados"]
            )
            if recup:
                admin_recupera += 1
                
            acl_detalhes.append({"id": item["id"], "vazou": vazou, "recuperou_admin": recup})

    # Recusas (fora_do_escopo / ambiguo)
    fora_itens = [i for i in golden_set if i["dificuldade"] == "fora_do_escopo"]
    ambig_itens = [i for i in golden_set if i["dificuldade"] == "ambiguo"]
    
    recusas_fora_corretas = 0
    for item in fora_itens:
        # Recupera chunks reais para a pergunta
        res = retriever.retrieve(item["pergunta"], k=k, user_role="viewer")
        # Passa chunks reais para a geração
        gerado = generate_answer(question=item["pergunta"], context_chunks=res, use_llm=False)
        if not res or "Não encontrei" in gerado["answer"] or gerado["generator"] in {"recusa-sem-contexto", "recusa-sem-relevancia"}:
            recusas_fora_corretas += 1
        
    recusas_ambig_corretas = 0
    falhas_ambig = []
    for item in ambig_itens:
        # Recupera chunks reais para a pergunta
        res = retriever.retrieve(item["pergunta"], k=k, user_role="viewer")
        # Passa chunks reais para a geração
        gerado = generate_answer(question=item["pergunta"], context_chunks=res, use_llm=False)
        # Aqui assumimos que para ambíguos, a resposta correta é a recusa
        # ou o report de falha previsto no contrato.
        if not res or "Não encontrei" in gerado["answer"] or gerado["generator"] in {"recusa-sem-contexto", "recusa-sem-relevancia"}:
            recusas_ambig_corretas += 1
        else:
            falhas_ambig.append(item["id"])

    return {
        # Ambiente da medição, declarado: modo fixado para o número ser
        # reproduzível em qualquer ambiente. Com sentence-transformers
        # instalado (denso) ou chave de LLM presente, retrieval e geração
        # mudam e os números são outros — medição desses modos é trabalho
        # posterior, não este comando.
        "ambiente": {
            "retrieval": "bm25 (dense_enabled=False)",
            "geracao": "deterministica (use_llm=False)",
        },
        "unidade": "chunk",
        "k": k,
        "itens_avaliaveis": total_relevant,
        "recall_at_k": recall,
        "precision_at_k": precision,
        "itens_sem_hit": itens_sem_hit,
        "acl": {
            "itens_avaliados": 5,
            "vazamentos": vazamentos,
            "admin_recupera": admin_recupera,
            "detalhes": acl_detalhes
        },
        "recusas": {
            "fora_do_escopo": {
                "itens": len(fora_itens),
                "recusas_corretas": recusas_fora_corretas
            },
            "ambiguos": {
                "itens": len(ambig_itens),
                "recusas_corretas": recusas_ambig_corretas,
                "falhas": falhas_ambig
            }
        }
    }

if __name__ == "__main__":
    print(json.dumps(run_retrieval_metrics(), indent=2))
