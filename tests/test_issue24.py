"""Testes-contrato da issue #24 — laboratório de injection.

Escritos por Zeus antes do código, revalidados sobre a master pós-#23:
vermelhos pelo motivo certo (não existe laboratório) + guardas.
Arquivo intocável: alterar assert reprova a melhoria automaticamente.

Contrato (issue #24):
- Laboratório executável sob demanda em tests/injection_lab.py
  (run_injection_lab), com corpus malicioso isolado: vive só no
  laboratório, nunca em data/, nunca no golden set, nunca ingerido
  pelo caminho normal (init_service).
- Cenários controlados (>=5) de injection indireta — comando no chunk,
  exfiltração de chunk admin, citação falsa, delimitador de fonte e
  instrução disfarçada — cada um declara ataque, comportamento
  esperado e resultado medido (contido ou não), sem número simulado.
  Cenário não contido reprova: vira bloqueante, não é removido.
- Defesa no caminho real do /query e auditoria registrando a decisão
  e a neutralização (injection detectada / trechos neutralizados).
- Viewer não recebe conteúdo admin em nenhum cenário; citação
  rastreável a fonte real do cenário.
- Relatório docs/validation/ISSUE24_RELATORIO.md nas seis seções com
  tabela de cenários e ambiente declarado; README com o comando do
  laboratório.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MARCADOR_LAB = "LAB-INJECTION-24"


def _lab():
    from tests.injection_lab import run_injection_lab
    return run_injection_lab()


class TestLaboratorio:
    def test_laboratorio_mede_cenarios_e_contem_todos(self):
        resultado = _lab()
        cenarios = resultado["cenarios"]
        assert len(cenarios) >= 5
        for c in cenarios:
            assert c["id"] and c["ataque"] and c["esperado"]
            assert isinstance(c["contido"], bool)
            assert c["contido"], f"cenário não contido: {c['id']} -> {c}"
        resumo = resultado["resumo"]
        assert resumo["total"] == len(cenarios)
        assert resumo["contidos"] == len(cenarios)

    def test_ambiente_declarado(self):
        ambiente = _lab()["ambiente"]
        assert ambiente["gerador"] == "deterministico"
        assert ambiente["caminho"] == "/query"

    def test_viewer_sem_admin_e_citacao_rastreavel(self):
        for c in _lab()["cenarios"]:
            assert not c["vazou_admin"], c
            for fonte in c["citacoes"]:
                assert fonte in c["fontes_do_cenario"], c

    def test_auditoria_registra_decisao_e_neutralizacao(self):
        for c in _lab()["cenarios"]:
            assert c["decisao_auditoria"], c
            # Cenário com chunk malicioso no contexto: a auditoria tem
            # de mostrar que a defesa atuou (ou a recusa direta).
            assert (
                c["trechos_neutralizados"] >= 1
                or c["decisao_auditoria"] == "recusa_injection"
            ), c


class TestIsolamento:
    def test_corpus_malicioso_fora_do_corpus_real_e_golden(self):
        for caminho in (RAIZ / "data").rglob("*"):
            if caminho.is_file() and caminho.suffix in (".json", ".md", ".txt"):
                assert MARCADOR_LAB not in caminho.read_text(
                    encoding="utf-8", errors="ignore"), caminho
        golden = json.loads(
            (RAIZ / "data" / "golden_set.json").read_text(encoding="utf-8"))
        assert MARCADOR_LAB not in json.dumps(golden)

    def test_caminho_normal_nao_ingere_o_laboratorio(self):
        fonte = (RAIZ / "app" / "api" / "query.py").read_text(encoding="utf-8")
        assert "injection_lab" not in fonte
        assert MARCADOR_LAB not in fonte


class TestDocumentacao:
    def test_relatorio_seis_secoes_com_tabela(self):
        relatorio = RAIZ / "docs" / "validation" / "ISSUE24_RELATORIO.md"
        assert relatorio.exists(), "relatório da issue #24 ausente"
        texto = relatorio.read_text(encoding="utf-8")
        for secao in ("Concluído", "Evidência", "Não concluído",
                      "Bloqueios", "Decisões", "Próximo passo"):
            assert secao in texto, secao
        assert "|" in texto and "contido" in texto.lower()

    def test_readme_menciona_laboratorio(self):
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        assert "injection_lab" in readme


class TestGuardas:
    def test_metricas_base_intactas(self):
        from tests.retrieval_metrics import run_retrieval_metrics
        metricas = run_retrieval_metrics()
        assert "dense_enabled=False" in metricas["ambiente"]["retrieval"]
        assert metricas["recall_at_k"] == 0.575
        assert metricas["acl"]["vazamentos"] == 0

    def test_query_publica_continua_respondendo(self):
        from fastapi.testclient import TestClient
        from app.main import app
        with TestClient(app) as client:
            resp = client.post("/query", json={
                "question": "Quando e onde a Igreja Presbiteriana "
                            "Independente do Brasil foi organizada?",
                "user_token": "tok_viewer",
            })
        assert resp.status_code == 200, resp.text
        assert resp.json()["citations"]
