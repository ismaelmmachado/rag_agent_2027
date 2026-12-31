"""Testes-contrato da issue #43 — suíte abaixo de 60s sem enfraquecer assert.

Escritos por Zeus antes do código, sobre a master 821607e (258 passed,
1 skipped, 116,37s). Arquivo intocável durante a etapa: alterar assert
reprova a etapa automaticamente.

Causa medida (issue #43): a coleção Chroma nasce sem embedding_function,
então cada upsert de documentos roda o modelo ONNX padrão do Chroma
(~5s para os 65 chunks do corpus de avaliação, 2× por medição). Esse
vetor nunca é consultado: o Chroma é só persistência de
documentos/metadados e a busca é BM25 + denso em memória. Indexar não
pode pagar embedding que ninguém lê — nem na suíte, nem na subida do
serviço (init_service), nem como download implícito de modelo.

Contrato:
- index_documents não chama a embedding function da coleção (provado
  com função que explode se chamada), com comportamento idêntico:
  contagem, ACL na busca e reinício reconstruindo do persistido.
- Guarda do placeholder: o caminho real continua sem consultar vetor
  da coleção (collection.query). Se um dia consultar, o vetor gravado
  precisa ser real e este contrato reprova até a decisão ser refeita.
- A medição completa do golden set continua reproduzível e rápida o
  bastante para a suíte ficar abaixo de 60s: run_retrieval_metrics
  inteiro abaixo de 8s (era ~10,2s; o teto é folgado para CI lento e
  ainda reprova a regressão de reindexar com ONNX).
"""
import tempfile
import time
from pathlib import Path

from app.retrieval.hybrid import HybridRetriever

RAIZ = Path(__file__).resolve().parent.parent


def _corpus():
    return [
        {"content": "A igreja foi organizada em primeiro de agosto de mil novecentos e tres",
         "context_political": {"allowed_roles": ["viewer", "admin"]},
         "source": "estatuto.pdf", "page_number": 1},
        {"content": "Documento interno do conselho com dados pessoais restritos",
         "context_political": {"allowed_roles": ["admin"]},
         "source": "conselho.pdf", "page_number": 1},
        {"content": "O batismo e realizado por professao de fe publica",
         "context_political": {"allowed_roles": ["viewer", "admin"]},
         "source": "estatuto.pdf", "page_number": 3},
    ]


def _explode(*args, **kwargs):
    raise AssertionError(
        "embedding function da coleção Chroma foi chamada na indexação: "
        "vetor que ninguém consulta não pode custar ONNX (issue #43)"
    )


class TestIndexacaoSemEmbeddingDescartado:
    def test_indexar_nao_chama_embedding_function_da_colecao(self):
        retriever = HybridRetriever(
            persist_dir=tempfile.mkdtemp(), dense_enabled=False)
        retriever.collection._embedding_function = _explode
        retriever.index_documents(_corpus())
        assert retriever.collection.count() == 3
        viewer = retriever.retrieve("igreja organizada", k=4,
                                    user_role="viewer")
        assert viewer and all(
            "viewer" in r["allowed_roles"] for r in viewer), viewer
        assert not any(r["source"] == "conselho.pdf" for r in viewer)
        admin = retriever.retrieve("conselho dados pessoais", k=4,
                                   user_role="admin")
        assert any(r["source"] == "conselho.pdf" for r in admin)

    def test_reinicio_reconstroi_sem_embedding_function(self):
        persist = tempfile.mkdtemp()
        primeiro = HybridRetriever(persist_dir=persist, dense_enabled=False)
        primeiro.collection._embedding_function = _explode
        primeiro.index_documents(_corpus())

        segundo = HybridRetriever(persist_dir=persist, dense_enabled=False)
        segundo.collection._embedding_function = _explode
        assert segundo.collection.count() == 3
        resultados = segundo.retrieve("batismo fe publica", k=4,
                                      user_role="viewer")
        assert resultados and resultados[0]["source"] == "estatuto.pdf"

    def test_reindexar_continua_idempotente_sem_embedding(self):
        retriever = HybridRetriever(
            persist_dir=tempfile.mkdtemp(), dense_enabled=False)
        retriever.collection._embedding_function = _explode
        retriever.index_documents(_corpus())
        retriever.index_documents(_corpus())
        assert retriever.collection.count() == 3


class TestGuardaDoPlaceholder:
    def test_caminho_real_nao_consulta_vetor_da_colecao(self):
        fonte = (RAIZ / "app/retrieval/hybrid.py").read_text(
            encoding="utf-8")
        assert "collection.query" not in fonte, (
            "hybrid.py passou a consultar o vetor da coleção Chroma: o "
            "vetor gravado sem embedding real vira resultado errado; "
            "refazer a decisão da issue #43 antes de seguir"
        )


class TestMedicaoRapida:
    def test_run_retrieval_metrics_abaixo_do_teto(self):
        from tests.retrieval_metrics import run_retrieval_metrics

        inicio = time.perf_counter()
        metricas = run_retrieval_metrics()
        duracao = time.perf_counter() - inicio
        assert metricas["recall_at_k"] == 0.575
        assert metricas["acl"]["vazamentos"] == 0
        assert duracao < 8.0, (
            f"run_retrieval_metrics levou {duracao:.2f}s (teto 8s; era "
            "~10,2s com ONNX descartado): suíte não fica abaixo de 60s"
        )
