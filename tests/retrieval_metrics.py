# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 6
# Métricas determinísticas de retrieval: recall@k e precision@k
# Sem custo de API — avalia se os chunks-fonte esperados são recuperados.
import json
import tempfile
from pathlib import Path

from app.ingestion.loader import ingest_document
from app.retrieval.hybrid import HybridRetriever

GOLDEN_SET = Path("data/golden_set.json")
ESTATUTO = "data/Estatuto da IPI do Brasil.pdf"
K = 4


def _parse_ref(ref: str):
    """'estatuto_ipi.pdf|1|Art. 1' -> (source, page)."""
    partes = ref.split("|")
    return partes[0], int(partes[1])


def _build_retriever() -> HybridRetriever:
    chunks = ingest_document(ESTATUTO, allowed_roles=["viewer"], source="estatuto_ipi.pdf")
    r = HybridRetriever(persist_dir=tempfile.mkdtemp())
    r.index_documents(chunks)
    return r


def run_retrieval_metrics():
    """Recall@k e precision@k sobre o golden set real (chunks-fonte esperados)."""
    gs = json.load(open(GOLDEN_SET))
    retriever = _build_retriever()

    # Itens avaliáveis: têm chunks-fonte esperados NO ESTATUTO (fonte estatuto_ipi.pdf)
    avaliaveis = [
        i for i in gs
        if i["chunks_fonte_esperados"]
        and all(_parse_ref(c)[0] == "estatuto_ipi.pdf" for c in i["chunks_fonte_esperados"])
    ]

    recall_hits = 0
    precision_total = 0.0
    detalhes = []
    for item in avaliaveis:
        esperados = {( _parse_ref(c)[0], _parse_ref(c)[1]) for c in item["chunks_fonte_esperados"]}
        results = retriever.retrieve(item["pergunta"], k=K, user_role=item["papel"])
        recuperados = {(r["source"], r["page_number"]) for r in results}
        # Recall@k: ao menos um chunk-fonte esperado no top-k
        hit = bool(esperados & recuperados)
        recall_hits += hit
        # Precision@k: fração do top-k que contém página esperada
        p_at_k = len(esperados & recuperados) / len(results) if results else 0.0
        precision_total += p_at_k
        if not hit:
            detalhes.append(item["id"])

    recall = recall_hits / len(avaliaveis) if avaliaveis else 0.0
    precision = precision_total / len(avaliaveis) if avaliaveis else 0.0
    return {
        "itens_avaliaveis": len(avaliaveis),
        "k": K,
        "recall_at_k": recall,
        "precision_at_k": precision,
        "itens_sem_hit": detalhes,
        "custo_usd": 0.0,  # determinístico: nenhuma chamada de API
        "modelo_juiz": None,
    }


if __name__ == "__main__":
    print(json.dumps(run_retrieval_metrics(), indent=2, ensure_ascii=False))
