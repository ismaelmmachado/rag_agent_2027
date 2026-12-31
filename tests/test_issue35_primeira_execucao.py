# Contrato da issue #35: primeira execução sem travar no download do
# modelo de embedding. Publicado antes do código; intocável na etapa.
#
# Desenho contratado:
# - RAG_RETRIEVAL_MODE=bm25|auto|dense (padrão auto).
#   bm25: nunca importa/baixa modelo; auto: só cache local
#   (local_files_only=True), sem download; dense: download permitido
#   com timeout declarado RAG_EMBED_TIMEOUT_S (padrão 60).
# - Sem cache/sem rede/timeout: responde BM25 em tempo limitado, com
#   motivo declarado nomeando a causa e RAG_RETRIEVAL_MODE=bm25.
# - Com cache ou download permitido: denso preservado.
# - dense_enabled=False (avaliação) vence o ambiente: BM25 declarado.
# Nenhum teste baixa modelo de verdade: sentence_transformers é falso.
import sys
import tempfile
import time
import types
from pathlib import Path

from app.retrieval.hybrid import HybridRetriever

ROOT = Path(__file__).parent.parent

CORPUS = [
    {"content": "A assembleia geral e o orgao maximo da igreja",
     "source": "a.pdf", "page_number": 1,
     "context_political": {"allowed_roles": ["viewer", "admin"]}},
    {"content": "A tesouraria cuida das financas e do orcamento anual",
     "source": "b.pdf", "page_number": 2,
     "context_political": {"allowed_roles": ["viewer", "admin"]}},
]


class _Emb:
    def __init__(self, n):
        self._rows = [[1.0, 0.0]] * n

    def tolist(self):
        return self._rows


def _st_falso(monkeypatch, comportamento):
    """Instala sentence_transformers falso; devolve lista de chamadas."""
    chamadas = []

    class FakeST:
        def __init__(self, nome, **kwargs):
            chamadas.append({"nome": nome, **kwargs})
            if comportamento == "explode":
                raise AssertionError("modelo nao deveria ser carregado")
            if comportamento == "sem_cache" and kwargs.get("local_files_only"):
                raise OSError("modelo nao esta no cache local")
            if comportamento == "sem_rede":
                raise ConnectionError("sem rede para baixar o modelo")
            if comportamento == "trava":
                time.sleep(5)

        def encode(self, textos, **kwargs):
            return _Emb(len(textos))

    modulo = types.ModuleType("sentence_transformers")
    modulo.SentenceTransformer = FakeST
    monkeypatch.setitem(sys.modules, "sentence_transformers", modulo)
    return chamadas


def _retriever(monkeypatch, modo=None, timeout=None, **kwargs):
    if modo is None:
        monkeypatch.delenv("RAG_RETRIEVAL_MODE", raising=False)
    else:
        monkeypatch.setenv("RAG_RETRIEVAL_MODE", modo)
    if timeout is None:
        monkeypatch.delenv("RAG_EMBED_TIMEOUT_S", raising=False)
    else:
        monkeypatch.setenv("RAG_EMBED_TIMEOUT_S", str(timeout))
    return HybridRetriever(persist_dir=tempfile.mkdtemp(), **kwargs)


def _primeira_pergunta(retriever):
    retriever.index_documents(CORPUS)
    resultados = retriever.retrieve(
        "assembleia geral orgao maximo", k=2, user_role="viewer")
    assert resultados and resultados[0]["content"].startswith("A assembleia geral")
    return resultados


def test_bm25_forcado_nao_tenta_carregar_modelo(monkeypatch):
    chamadas = _st_falso(monkeypatch, "explode")
    retriever = _retriever(monkeypatch, modo="bm25")
    resultados = _primeira_pergunta(retriever)
    assert chamadas == []
    assert retriever.retrieval_mode == "bm25"
    assert retriever.dense_available is False
    assert all(r["dense_score"] == 0.0 for r in resultados)
    assert resultados[0]["score"] == resultados[0]["bm25_score"]


def test_auto_sem_cache_responde_bm25_sem_baixar(monkeypatch):
    chamadas = _st_falso(monkeypatch, "sem_cache")
    retriever = _retriever(monkeypatch)  # sem env: padrão seguro
    inicio = time.monotonic()
    _primeira_pergunta(retriever)
    assert time.monotonic() - inicio < 5
    assert retriever.retrieval_mode == "auto"
    assert retriever.dense_available is False
    assert chamadas and all(c.get("local_files_only") is True for c in chamadas)
    status = retriever.retrieval_status()
    assert "cache" in status["detalhe"].lower()
    assert "RAG_RETRIEVAL_MODE=bm25" in status["detalhe"]


def test_auto_com_cache_preserva_denso(monkeypatch):
    chamadas = _st_falso(monkeypatch, "ok")
    retriever = _retriever(monkeypatch, modo="auto")
    resultados = _primeira_pergunta(retriever)
    assert retriever.dense_available is True
    assert all(c.get("local_files_only") is True for c in chamadas)
    assert resultados[0]["dense_score"] > 0


def test_dense_permite_download_e_preserva_denso(monkeypatch):
    chamadas = _st_falso(monkeypatch, "ok")
    retriever = _retriever(monkeypatch, modo="dense")
    resultados = _primeira_pergunta(retriever)
    assert retriever.retrieval_mode == "dense"
    assert retriever.dense_available is True
    assert chamadas and not chamadas[0].get("local_files_only")
    assert resultados[0]["dense_score"] > 0


def test_dense_travado_no_download_responde_no_timeout(monkeypatch):
    _st_falso(monkeypatch, "trava")
    retriever = _retriever(monkeypatch, modo="dense", timeout=0.2)
    inicio = time.monotonic()
    _primeira_pergunta(retriever)
    assert time.monotonic() - inicio < 3
    assert retriever.dense_available is False
    detalhe = retriever.retrieval_status()["detalhe"]
    assert "timeout" in detalhe.lower()
    assert "RAG_RETRIEVAL_MODE=bm25" in detalhe


def test_dense_sem_rede_falha_claro_e_responde_bm25(monkeypatch):
    _st_falso(monkeypatch, "sem_rede")
    retriever = _retriever(monkeypatch, modo="dense")
    _primeira_pergunta(retriever)
    assert retriever.dense_available is False
    detalhe = retriever.retrieval_status()["detalhe"]
    assert "ConnectionError" in detalhe
    assert "RAG_RETRIEVAL_MODE=bm25" in detalhe


def test_modo_invalido_cai_para_bm25_declarado(monkeypatch):
    chamadas = _st_falso(monkeypatch, "explode")
    retriever = _retriever(monkeypatch, modo="xyz")
    _primeira_pergunta(retriever)
    assert chamadas == []
    assert retriever.retrieval_mode == "bm25"
    assert retriever.dense_available is False
    assert "xyz" in retriever.retrieval_status()["detalhe"]


def test_dense_desligado_vence_ambiente(monkeypatch):
    chamadas = _st_falso(monkeypatch, "explode")
    retriever = _retriever(monkeypatch, modo="dense", dense_enabled=False)
    _primeira_pergunta(retriever)
    assert chamadas == []
    assert retriever.retrieval_mode == "bm25"
    assert retriever.dense_available is False


def test_status_declarado_e_timeout_padrao(monkeypatch):
    _st_falso(monkeypatch, "ok")
    retriever = _retriever(monkeypatch, modo="dense", timeout="abc")
    status = retriever.retrieval_status()
    assert status["mode"] == "dense"
    assert status["embed_model"]
    assert status["timeout_s"] == 60
    assert "dense_available" in status


def test_health_declara_modo_sem_carregar_modelo(monkeypatch):
    _st_falso(monkeypatch, "explode")
    monkeypatch.setenv("RAG_RETRIEVAL_MODE", "bm25")
    from fastapi.testclient import TestClient

    from app.main import app

    resp = TestClient(app).get("/health")
    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["status"] == "ok"
    assert corpo["retrieval"]["mode"] == "bm25"


def test_primeira_pergunta_api_em_bm25_sem_download(monkeypatch):
    _st_falso(monkeypatch, "explode")
    monkeypatch.setenv("RAG_RETRIEVAL_MODE", "bm25")
    import app.api.query as query_mod
    from fastapi.testclient import TestClient

    from app.main import app

    anterior = query_mod.RETRIEVER
    query_mod.RETRIEVER = None
    try:
        inicio = time.monotonic()
        resp = TestClient(app).post("/query", json={
            "question": "Qual o papel do conselho na igreja? (issue35)",
            "user_token": "tok_viewer",
        })
        assert time.monotonic() - inicio < 30
        assert resp.status_code == 200
        assert resp.json()["answer"]
        assert query_mod.RETRIEVER.retrieval_mode == "bm25"
        assert query_mod.RETRIEVER.dense_available is False
    finally:
        query_mod.RETRIEVER = anterior


def test_documentacao_e_config_declaram_modos():
    for nome in ("README.md", "MANUAL.md"):
        texto = (ROOT / nome).read_text(encoding="utf-8")
        assert "RAG_RETRIEVAL_MODE" in texto, nome
        assert "RAG_EMBED_TIMEOUT_S" in texto, nome
        for modo in ("bm25", "auto", "dense"):
            assert modo in texto, (nome, modo)
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "RAG_RETRIEVAL_MODE=auto" in env_example
    assert "RAG_EMBED_TIMEOUT_S" in env_example
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "RAG_RETRIEVAL_MODE" in compose
    assert "RAG_EMBED_TIMEOUT_S" in compose
