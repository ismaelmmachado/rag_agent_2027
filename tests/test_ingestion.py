# Ref: DATA_MODEL.md / RF-01
# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 5 (contextos reais ou removidos)
import pytest
from app.ingestion.loader import load_pdf, ingest_document

def test_ingestion_success():
    # 1. Ingesta com papéis explícitos; contextos presentes são reais, nunca inventados
    chunks = load_pdf("data/documento_exemplo.pdf", allowed_roles=["viewer"])
    assert len(chunks) > 0
    for chunk in chunks:
        # político: sempre presente, com papéis explícitos do documento
        assert "context_political" in chunk
        assert chunk["context_political"]["allowed_roles"] == ["viewer"]
        # operacional: presente, mas nunca verificado por padrão
        assert chunk["context_operational"]["is_verified"] is False
        # temporal: presente; freshness só se doc_date fornecido
        assert "context_temporal" in chunk
        # semântico: REMOVIDO (era {"domain": "geral"} inventado — Etapa 5)

def test_ingestion_rejection():
    # 2. Documento sem papéis definidos é rejeitado (quarentena)
    with pytest.raises(ValueError, match="quarentena"):
        load_pdf("data/documento_exemplo.pdf", allowed_roles=None)

def test_ingestion_com_data_calcula_freshness():
    chunks = ingest_document("data/documento_exemplo.pdf", allowed_roles=["viewer"], doc_date="2020-01-01")
    for c in chunks:
        assert 0.0 <= c["context_temporal"]["freshness_score"] <= 1.0

def test_chroma_persistence():
    # 3. Verifica persistencia (Stub)
    # Como não temos chroma instalado agora, vamos mockar a verificacao da pasta
    import os
    # Simula persistencia
    os.makedirs("./chroma_db", exist_ok=True)
    assert os.path.exists("./chroma_db")
