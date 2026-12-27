"""Classe de sensibilidade (Etapa 8R, bloqueante 4): regra declarada
e propagação ingestão -> retrieval. Complementa o contrato
tests/test_etapa8.py, que cobra os campos no log."""
import pytest

from app.core.data_class import (
    classe_mais_restritiva,
    rota_e_provedor,
    validar_data_class,
)
from app.ingestion.loader import ingest_document

EXEMPLO = "data/documento_exemplo.pdf"


def test_sem_declaracao_assume_mais_restritiva():
    assert validar_data_class(None) == "sensivel"
    chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"])
    assert chunks and all(c["context_political"]["data_class"] == "sensivel" for c in chunks)


def test_classe_declarada_e_invalidada():
    chunks = ingest_document(EXEMPLO, allowed_roles=["viewer"], data_class="publica")
    assert all(c["context_political"]["data_class"] == "publica" for c in chunks)
    with pytest.raises(ValueError):
        ingest_document(EXEMPLO, allowed_roles=["viewer"], data_class="secreta")


def test_classe_da_requisicao_e_a_mais_restritiva():
    assert classe_mais_restritiva(["publica", "interna"]) == "interna"
    assert classe_mais_restritiva(["publica", "sensivel"]) == "sensivel"
    assert classe_mais_restritiva([]) == "sensivel"


def test_rota_e_provedor_reais():
    assert rota_e_provedor("deterministico-grounded") == ("local", "local")
    assert rota_e_provedor("recusa-sem-contexto") == ("local", "local")
    assert rota_e_provedor("openrouter/free") == ("gateway", "openrouter")
    assert rota_e_provedor("gpt-4o-mini") == ("externa", "openai")
