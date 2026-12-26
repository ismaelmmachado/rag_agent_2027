# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 4
# Fusão denso+BM25 real, ACL sem fome de top-k, IDs estáveis, reindexação idempotente
import pytest
import tempfile
from app.retrieval.hybrid import HybridRetriever


def _retriever_isolado():
    """Retriever com persist_dir temporário: cada teste isolado do estado anterior."""
    tmp = tempfile.mkdtemp()
    return HybridRetriever(persist_dir=tmp)


def _corpus():
    return [
        {"content": "A igreja foi organizada em primeiro de agosto de mil novecentos e tres", "context_political": {"allowed_roles": ["viewer", "admin"]}, "source": "estatuto.pdf", "page_number": 1},
        {"content": "A assembleia geral e o orgao maximo da igreja e deliberativa", "context_political": {"allowed_roles": ["viewer", "admin"]}, "source": "estatuto.pdf", "page_number": 2},
        {"content": "Documento interno do conselho com dados pessoais restritos", "context_political": {"allowed_roles": ["admin"]}, "source": "conselho.pdf", "page_number": 1},
        {"content": "O batismo e realizado por professao de fe publica", "context_political": {"allowed_roles": ["viewer", "admin"]}, "source": "estatuto.pdf", "page_number": 3},
        {"content": "Registro financeiro interno da tesouraria", "context_political": {"allowed_roles": ["admin"]}, "source": "financas.pdf", "page_number": 5},
    ]


class TestFusaoDensaBM25:
    def test_scores_densa_sao_usados_na_fusao(self):
        """A busca densa (Chroma) não pode ser consultada e descartada.
        O resultado final deve refletir a fusão denso+BM25, não só BM25."""
        retriever = _retriever_isolado()
        retriever.index_documents(_corpus())
        results = retriever.retrieve("assembleia geral orgao maximo", k=3, user_role="viewer")
        # O chunk da assembleia deve ranquear primeiro (denso dá similaridade semântica alta)
        assert results[0]["content"].startswith("A assembleia geral"), (
            f"Chunk errado no topo: {results[0]['content'][:60]}"
        )

    def test_resultado_tem_componentes_da_fusao(self):
        """Cada resultado deve expor o score denso e o BM25 usados na fusão."""
        retriever = _retriever_isolado()
        retriever.index_documents(_corpus())
        results = retriever.retrieve("igreja", k=3, user_role="viewer")
        for r in results:
            assert "dense_score" in r, "resultado sem score denso"
            assert "bm25_score" in r, "resultado sem score bm25"


class TestACLsemFomeDeTopk:
    def test_viewer_recebe_conteudo_mesmo_com_admin_no_topo(self):
        """Se os k primeiros candidatos são admin, o viewer ainda recebe
        os k chunks viewer seguintes (expansão de candidatos)."""
        # Corpus onde os 3 mais relevantes para 'igreja' são admin
        corpus = [
            {"content": "igreja dados confidenciais restritos um", "context_political": {"allowed_roles": ["admin"]}, "source": "a.pdf", "page_number": 1},
            {"content": "igreja dados confidenciais restritos dois", "context_political": {"allowed_roles": ["admin"]}, "source": "a.pdf", "page_number": 2},
            {"content": "igreja dados confidenciais restritos tres", "context_political": {"allowed_roles": ["admin"]}, "source": "a.pdf", "page_number": 3},
            {"content": "historia da igreja presbiteriana independente", "context_political": {"allowed_roles": ["viewer"]}, "source": "b.pdf", "page_number": 1},
        ]
        retriever = _retriever_isolado()
        retriever.index_documents(corpus)
        results = retriever.retrieve("igreja", k=2, user_role="viewer")
        contents = [r["content"] for r in results]
        # viewer deve receber o chunk viewer (não top-k vazio nem só admin)
        assert "historia da igreja presbiteriana independente" in contents, (
            f"Viewer ficou com fome de top-k: {contents}"
        )
        assert all("confidenciais" not in c for c in contents)


class TestReindexacaoIdempotente:
    def test_reindexar_duas_vezes_nao_duplica(self):
        """Reindexar o mesmo corpus 2x não pode duplicar chunks."""
        retriever = _retriever_isolado()
        retriever.index_documents(_corpus())
        n1 = retriever.collection.count()
        retriever.index_documents(_corpus())
        n2 = retriever.collection.count()
        assert n1 == n2 == 5, f"Reindexação duplicou: {n1} -> {n2}"

    def test_estado_reconstruido_apos_reinicio(self):
        """Novo HybridRetriever (reinício) reconstrói o estado do persist_dir
        sem reindexar: mesma contagem e mesmas buscas."""
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmp:
            retriever1 = HybridRetriever(persist_dir=tmp)
            retriever1.index_documents(_corpus())
            # Reinício: nova instância sobre o mesmo persist_dir
            retriever2 = HybridRetriever(persist_dir=tmp)
            assert retriever2.collection.count() == 5, (
                f"Estado não reconstruído após reinício: {retriever2.collection.count()}"
            )


class TestIdsProveniencia:
    def test_chunks_tem_fonte_pagina_e_id_estavel(self):
        """Cada chunk precisa de id estável (hash) + fonte + página (citação rastreável)."""
        retriever = _retriever_isolado()
        retriever.index_documents(_corpus())
        results = retriever.retrieve("igreja", k=3, user_role="viewer")
        for r in results:
            assert "chunk_id" in r, "sem id estável"
            assert "source" in r, "sem fonte (citação impossível)"
            assert "page_number" in r, "sem página (citação impossível)"
