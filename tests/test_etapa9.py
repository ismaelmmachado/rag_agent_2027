"""Testes-contrato da Etapa 9R — reranker: prova de ganho ou remoção.

Escritos por Zeus, revalidados sobre a master f5cd479 (pós-merge da 8R).
Regra do protocolo: arquivo de teste de Zeus é intocável; alterar assert
reprova a etapa automaticamente.

Contrato (plano, Etapa 9R): decisão com os dois números, ou código fora.
- Medição reproduzível em tests/reranker_metrics.py::run_reranker_metrics,
  ambiente declarado (BM25, dense_enabled=False), recall/precision POR
  CHUNK com e sem reranker sobre o golden set, treino/teste separados sem
  vazamento, latência registrada. Nenhuma métrica simulada: o comando roda
  a medição de verdade.
- Se o reranker fica: ganho consistente no conjunto de teste E presença no
  caminho real (/query via retriever), não componente isolado.
- Se sai: app/retrieval/reranker.py ausente, sem import residual, sem
  dependência órfã (scikit-learn) e sem alegação de reranker ativo na
  documentação de estado (README/CHECKLIST).
- Relatório docs/validation/ETAPA9R_RELATORIO.md com os dois cenários,
  ambiente, latência e a decisão.
"""
import json
import os
import re

import pytest

RELATORIO = "docs/validation/ETAPA9R_RELATORIO.md"
RERANKER = "app/retrieval/reranker.py"


def _metricas():
    try:
        from tests.reranker_metrics import run_reranker_metrics
    except ImportError as exc:
        pytest.fail(
            "tests/reranker_metrics.py::run_reranker_metrics ausente: "
            f"medição com/sem reranker não é reproduzível ({exc})"
        )
    return run_reranker_metrics()


def _reranker_presente():
    return os.path.exists(RERANKER)


class TestDecisaoRegistrada:
    def test_relatorio_com_dois_cenarios_e_decisao(self):
        assert os.path.exists(RELATORIO), f"{RELATORIO} ausente: decisão sem registro"
        texto = open(RELATORIO, encoding="utf-8").read().lower()
        for termo in ("recall", "precision", "latência", "ambiente",
                      "treino", "teste"):
            assert termo in texto, f"relatório sem '{termo}'"
        assert "sem reranker" in texto, "relatório sem cenário sem reranker"
        assert ("com reranker" in texto or "remov" in texto), \
            "relatório sem cenário com reranker nem decisão de remoção"


class TestMedicaoReproduzivel:
    def test_ambiente_declarado_e_unidade_chunk(self):
        m = _metricas()
        amb = m.get("ambiente", {})
        assert "bm25" in str(amb.get("retrieval", "")).lower(), \
            f"ambiente de retrieval não declarado/fixado: {amb}"
        assert m.get("unidade") == "chunk", f"unidade não é chunk: {m.get('unidade')}"

    def test_treino_teste_sem_vazamento(self):
        m = _metricas()
        treino = set(m.get("treino_ids", []))
        teste = set(m.get("teste_ids", []))
        assert treino and teste, "split treino/teste vazio ou ausente"
        assert not (treino & teste), f"vazamento treino∩teste: {treino & teste}"
        golden = {i["id"] for i in json.load(open("data/golden_set.json"))}
        assert teste <= golden, "teste fora do golden set"

    def test_numeros_com_sem_e_latencia(self):
        m = _metricas()
        sem = m.get("sem_reranker", {})
        for campo in ("recall_at_k", "precision_at_k", "latencia_ms_media"):
            assert isinstance(sem.get(campo), (int, float)), \
                f"sem_reranker.{campo} ausente/não numérico: {sem}"
        if _reranker_presente():
            com = m.get("com_reranker", {})
            for campo in ("recall_at_k", "precision_at_k", "latencia_ms_media"):
                assert isinstance(com.get(campo), (int, float)), \
                    f"com_reranker.{campo} ausente/não numérico: {com}"
            ganho = (com["recall_at_k"] > sem["recall_at_k"]
                     or com["precision_at_k"] > sem["precision_at_k"])
            assert ganho, (
                "reranker presente sem ganho no teste "
                f"(recall {sem['recall_at_k']}->{com['recall_at_k']}, "
                f"precision {sem['precision_at_k']}->{com['precision_at_k']}): "
                "sem ganho consistente, o plano manda remover"
            )


class TestCaminhoRealOuAusencia:
    def test_reranker_no_caminho_real_ou_removido_limpo(self):
        if _reranker_presente():
            fontes = ""
            for caminho in ("app/api/query.py", "app/retrieval/hybrid.py"):
                fontes += open(caminho, encoding="utf-8").read()
            assert re.search(r"rerank", fontes, re.IGNORECASE), \
                "reranker existe mas não está no caminho real (/query/retriever)"
        else:
            for raiz, _, arquivos in os.walk("app"):
                for nome in arquivos:
                    if nome.endswith(".py"):
                        texto = open(os.path.join(raiz, nome), encoding="utf-8").read()
                        assert "reranker" not in texto.lower(), \
                            f"import/referência residual em {raiz}/{nome}"
            req = open("requirements.txt", encoding="utf-8").read()
            assert "scikit-learn" not in req, \
                "scikit-learn órfão no requirements após remoção"
            for doc in ("README.md", "CHECKLIST.md"):
                texto = open(doc, encoding="utf-8").read().lower()
                assert not re.search(r"reranker[^\n]*(✅|ativo|no pipeline)", texto), \
                    f"{doc} alega reranker ativo após remoção"


class TestGuardas:
    def test_recall_base_e_ambiente_intactos(self):
        from tests.retrieval_metrics import run_retrieval_metrics
        m = run_retrieval_metrics()
        assert m["ambiente"]["retrieval"].startswith("bm25")
        assert m["recall_at_k"] == pytest.approx(0.575)
        assert m["precision_at_k"] == pytest.approx(0.14375)

    def test_acl_intacta(self):
        from tests.retrieval_metrics import run_retrieval_metrics
        m = run_retrieval_metrics()
        assert m["acl"]["vazamentos"] == 0
        assert m["acl"]["admin_recupera"] == 5
