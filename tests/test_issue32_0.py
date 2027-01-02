"""Contrato da etapa 32.0 (issue #32): consertar a régua, não a busca.

Âncora válida = fonte|página|trecho literal que existe em exatamente um
chunk daquela fonte e página. Perguntas e respostas esperadas intocadas.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = json.loads((ROOT / "data/golden_set.json").read_text(encoding="utf-8"))

# Hash de (id, pergunta, resposta_esperada) na master ac880cb: a 32.0 só
# pode corrigir âncora, nunca editar pergunta/resposta para a métrica fechar.
HASH_PERGUNTAS = "7d81f5354b379c094a6e6c8e80243b8c991f742dba2c1e33a178584401f2417b"


def _chunks():
    from app.ingestion.loader import ingest_document
    from tests.retrieval_metrics import CORPUS_SOURCES

    chunks = []
    for source, (path, roles) in CORPUS_SOURCES.items():
        chunks.extend(ingest_document(path, allowed_roles=roles, source=source))
    return chunks


def test_perguntas_e_respostas_intocadas():
    s = json.dumps(
        [(i["id"], i["pergunta"], i["resposta_esperada"]) for i in GOLDEN],
        ensure_ascii=False, sort_keys=True,
    )
    assert hashlib.sha256(s.encode()).hexdigest() == HASH_PERGUNTAS


def test_zero_ancoras_impossiveis_ou_ambiguas():
    from tests.validate_golden_set import validate_anchors

    erros = validate_anchors(GOLDEN, _chunks())
    assert erros == [], f"âncoras inválidas: {erros}"


def test_validador_reprova_ancora_inexistente_e_ambigua():
    from tests.validate_golden_set import validate_anchors

    chunks = [
        {"source": "a.pdf", "page_number": 1, "content": "texto repetido aqui"},
        {"source": "a.pdf", "page_number": 1, "content": "outro texto repetido"},
        {"source": "a.pdf", "page_number": 2, "content": "trecho único"},
    ]
    itens = [
        {"id": "x1", "chunks_fonte_esperados": ["a.pdf|1|não existe"]},
        {"id": "x2", "chunks_fonte_esperados": ["a.pdf|1|texto repetido"]},
        {"id": "x3", "chunks_fonte_esperados": ["a.pdf|2|trecho único"]},
        {"id": "x4", "chunks_fonte_esperados": ["a.pdf|9|trecho único"]},
    ]
    erros = validate_anchors(itens, chunks)
    assert len(erros) == 3, erros
    assert not any("x3" in e for e in erros)


def test_metrica_casa_fonte_pagina_e_trecho():
    """Substring solta não conta: fonte e página da ref precisam bater."""
    from tests.retrieval_metrics import chunk_matches_ref

    chunk = {"source": "estatuto_ipi.pdf", "page_number": 5,
             "content": "Art. 39 – vigorará após registro"}
    assert not chunk_matches_ref(chunk, "estatuto_ipi.pdf|1|Art. 3")
    assert chunk_matches_ref(chunk, "estatuto_ipi.pdf|5|Art. 39")
    assert not chunk_matches_ref(chunk, "outro.pdf|5|Art. 39")
