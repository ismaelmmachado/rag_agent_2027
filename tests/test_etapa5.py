# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 5
# Chunking por estrutura, allowed_roles explícito por documento, contextos reais
import pytest
from datetime import date

ESTATUTO = "data/Estatuto da IPI do Brasil.pdf"
EXEMPLO = "data/documento_exemplo.pdf"


class TestPapeisExplicitos:
    def test_documento_sem_papeis_rejeitado(self):
        """Documento sem allowed_roles é rejeitado — nunca nasce público."""
        from app.ingestion.loader import ingest_document
        with pytest.raises(ValueError, match="pap[eé]is|quarentena"):
            ingest_document(ESTATUTO, allowed_roles=None)

    def test_papeis_vazios_rejeitados(self):
        from app.ingestion.loader import ingest_document
        with pytest.raises(ValueError):
            ingest_document(ESTATUTO, allowed_roles=[])

    def test_sem_heuristica_conselho(self):
        """Nenhuma regra 'contém conselho': papéis vêm do metadado explícito.
        O Estatuto contém 'conselho' no texto, mas com allowed_roles=['viewer']
        todos os chunks devem permitir viewer."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(ESTATUTO, allowed_roles=["viewer"])
        assert len(chunks) > 50
        for c in chunks:
            assert "viewer" in c["context_political"]["allowed_roles"], (
                f"chunk sem viewer apesar de metadado explícito: {c['content'][:50]}"
            )

    def test_documento_sensivel_admin(self):
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(ESTATUTO, allowed_roles=["admin"])
        for c in chunks:
            assert c["context_political"]["allowed_roles"] == ["admin"]


class TestContextosReais:
    def test_nada_nasce_verificado(self):
        """Nenhum chunk nasce is_verified=True automaticamente."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"])
        for c in chunks:
            assert c["context_operational"]["is_verified"] is False, (
                f"chunk nasceu verificado sem revisão: {c['content'][:50]}"
            )

    def test_freshness_calculada_da_data(self):
        """Com doc_date, freshness é calculada (0..1), não fixa 1.0."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"], doc_date="2020-01-01")
        hoje = date.today()
        esperada = max(0.0, 1.0 - (hoje - date(2020, 1, 1)).days / 3650)
        for c in chunks:
            assert abs(c["context_temporal"]["freshness_score"] - esperada) < 0.01

    def test_sem_data_freshness_ausente(self):
        """Sem doc_date, o campo freshness não existe (removido, não inventado)."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"])
        for c in chunks:
            assert "freshness_score" not in c["context_temporal"], (
                "freshness presente sem data do documento — valor inventado"
            )


    def test_freshness_data_futura_limitada_a_um(self):
        """Data futura não inventa freshness > 1.0 (Etapa 5R)."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"], doc_date="2999-01-01")
        for c in chunks:
            assert c["context_temporal"]["freshness_score"] == 1.0

    def test_sem_contexto_semantico_inventado(self):
        """Nenhum chunk carrega domain/context_semantic sem fonte real (5R):
        o stub inventava {"domain": "geral"}; o contrato é a ausência."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"])
        for c in chunks:
            assert "context_semantic" not in c
            assert "domain" not in c

    def test_contrato_exato_de_campos_do_chunk(self):
        """Chunk só carrega proveniência real e contextos derivados da
        fonte/metadado explícito — nenhum campo a mais (Etapa 5R)."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"])
        esperado = {
            "content", "source", "page_number",
            "context_political", "context_operational", "context_temporal",
        }
        for c in chunks:
            assert set(c.keys()) == esperado
            assert c["source"] == "documento_exemplo.pdf"
            assert c["page_number"] >= 1


class TestChunkingPorEstrutura:
    def test_artigos_nao_fragmentados(self):
        """Cada Art. do Estatuto começa um chunk e contém seu texto completo.
        Antes: Art. 1º era espalhado em 5 chunks por chunking por linha."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(ESTATUTO, allowed_roles=["viewer"])
        artigos = [c for c in chunks if c["content"].startswith("Art.")]
        assert len(artigos) >= 10, f"Estatuto deveria gerar >=10 chunks de artigo, gerou {len(artigos)}"
        art1 = next(c for c in artigos if c["content"].startswith("Art. 1"))
        assert "primeiro de agosto" in art1["content"], (
            "Art. 1º fragmentado: continuação não está no mesmo chunk"
        )

    def test_tabela_preservada_celulas_nao_descartadas(self):
        """Tabela do documento de exemplo fica em bloco único; célula curta
        (ex.: valor 'R$ 0') não é descartada silenciosamente."""
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"])
        todo = "\n".join(c["content"] for c in chunks)
        # células da tabela de taxas devem existir
        assert "R$ 200,00" in todo, "célula de valor descartada"
        # e o bloco da tabela não é picotado em linhas soltas: existe chunk
        # contendo cabeçalho E dado juntos
        tabela = [c for c in chunks if "Taxa" in c["content"] and "200,00" in c["content"]]
        assert tabela, "tabela fragmentada: cabeçalho e dados em chunks separados"

    def test_bloco_unitario_tabela_sintetica(self):
        """Chunker estrutural puro: linhas tabulares contíguas formam um bloco."""
        from app.ingestion.loader import structural_blocks
        texto = (
            "Introdução em prosa normal.\n"
            "\n"
            "Item  Valor  Obs\n"
            "X  10  nada\n"
            "Y  20  nada\n"
            "\n"
            "Fim da prosa."
        )
        blocks = structural_blocks(texto)
        tabela = [b for b in blocks if "Item" in b]
        assert tabela and "Y" in tabela[0], "linhas da tabela não formaram bloco único"


class TestCitabilidade:
    def test_chunks_tem_fonte_e_pagina(self):
        from app.ingestion.loader import ingest_document
        chunks = ingest_document(ESTATUTO, allowed_roles=["viewer"], source="estatuto_ipi.pdf")
        for c in chunks:
            assert c["source"] == "estatuto_ipi.pdf"
            assert c["page_number"] >= 1
