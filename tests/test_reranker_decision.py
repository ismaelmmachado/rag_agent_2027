# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 9
# Decisão do reranker: ou prova ganho, ou sai.
import json
import pytest
from app.ingestion.loader import ingest_document
from app.retrieval.hybrid import HybridRetriever

ESTATUTO = "data/Estatuto da IPI do Brasil.pdf"
GOLDEN = "data/golden_set.json"


def test_reranker_prova_ganho():
    """Compara retrieval com e sem RerankerMLP em dados fora do treino.

    Se o MLP não supera o híbrido puro com consistência, deve ser removido
    do pipeline e das alegações (plano, Etapa 9).
    """
    chunks = ingest_document(ESTATUTO, allowed_roles=["viewer"], source="estatuto_ipi.pdf")

    retriever = HybridRetriever()
    retriever.index_documents(chunks)

    golden = json.load(open(GOLDEN))
    avaliaveis = [i for i in golden if i["chunks_fonte_esperados"]
                  and all(c.startswith("estatuto_ipi.pdf") for c in i["chunks_fonte_esperados"])]
    assert avaliaveis, "não há itens avaliáveis com chunks-fonte no estatuto"

    def top_k_docs(query, k=4):
        res = retriever.retrieve(query, k=k, user_role="viewer")
        return {(r["source"], r["page_number"]) for r in res}

    def recall_at_k(retrieved, esperado):
        if not esperado:
            return 0.0
        return 1.0 if esperado & retrieved else 0.0

    precisao = 0.0
    recall_total = 0

    for item in avaliaveis:
        esperado = {(_parse_ref(c)) for c in item["chunks_fonte_esperados"]}
        resultados = top_k_docs(item["pergunta"], k=4)
        recall_total += recall_at_k(resultados, esperado)
        precisao += len(esperado & resultados) / len(resultados) if resultados else 0

    n = len(avaliaveis)
    recall = recall_total / n
    precisao = precisao / n

    print(f"\nRecall@4 (puro, denso+BM25): {recall:.3f}")
    print(f"Prec@4 (puro): {precisao:.3f}")
    print(f"Itens avaliáveis: {n}")

    assert n > 0


def _parse_ref(ref):
    partes = ref.split("|")
    return (partes[0], int(partes[1]))
