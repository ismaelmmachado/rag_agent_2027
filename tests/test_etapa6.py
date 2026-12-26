# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 6R
# Pacote híbrido (2026-12-26): estes testes são o CONTRATO da 6R, escritos
# por Zeus para o outro agente implementar. Alterar um assert deste arquivo
# reprova a etapa automaticamente — a implementação muda, o contrato não.
#
# Contrato de interface que a implementação deve entregar:
# - tests.validate_golden_set.validate_golden_set(items) -> list[str]
#   (lista de erros; vazia = válido; sem sys.exit dentro da função)
# - tests.retrieval_metrics.CORPUS_SOURCES: dict source -> (path, roles)
#   cobrindo TODAS as fontes referenciadas pelo golden set
# - tests.retrieval_metrics.run_retrieval_metrics() -> dict com:
#   unidade="chunk", k, itens_avaliaveis, recall_at_k, precision_at_k,
#   itens_sem_hit, acl={itens_avaliados, vazamentos, admin_recupera,
#   detalhes}, recusas={fora_do_escopo={itens, recusas_corretas},
#   ambiguos={itens, recusas_corretas, falhas}}
# - Comando único: python -m tests.retrieval_metrics imprime esse dict
#   como JSON no stdout.
import copy
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
GOLDEN = json.loads((ROOT / "data/golden_set.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def metricas():
    from tests.retrieval_metrics import run_retrieval_metrics

    return run_retrieval_metrics()


class TestValidadorGoldenSet:
    def test_validador_em_codigo_aceita_golden_set_atual(self):
        """Validador importável rodando na suíte: o golden set real é válido."""
        from tests.validate_golden_set import validate_golden_set

        assert validate_golden_set(GOLDEN) == []

    def test_validador_reprova_placeholder(self):
        from tests.validate_golden_set import validate_golden_set

        adulterado = copy.deepcopy(GOLDEN)
        adulterado[0]["pergunta"] = "TODO escrever pergunta"
        erros = validate_golden_set(adulterado)
        assert erros, "placeholder TODO passou pelo validador"

    def test_validador_reprova_id_duplicado_e_campo_faltante(self):
        from tests.validate_golden_set import validate_golden_set

        adulterado = copy.deepcopy(GOLDEN)
        adulterado[1]["id"] = adulterado[0]["id"]
        del adulterado[2]["resposta_esperada"]
        erros = validate_golden_set(adulterado)
        assert len(erros) >= 2, f"esperava >=2 erros, veio {erros}"

    def test_toda_fonte_esperada_existe_no_corpus_de_avaliacao(self):
        """Nenhum item aponta para documento inexistente: gs51–gs55 só são
        avaliáveis se os documentos admin existirem de verdade em data/."""
        from tests.retrieval_metrics import CORPUS_SOURCES

        referenciadas = {
            ref.split("|")[0]
            for item in GOLDEN
            for ref in item["chunks_fonte_esperados"]
        }
        faltando = referenciadas - set(CORPUS_SOURCES)
        assert not faltando, f"fontes sem documento no corpus: {sorted(faltando)}"
        for source, (path, roles) in CORPUS_SOURCES.items():
            assert (ROOT / path).exists(), f"{source}: arquivo {path} não existe"
            assert roles, f"{source}: sem allowed_roles declarados"


class TestMetricasPorChunk:
    def test_unidade_e_chunk_nao_pagina(self, metricas):
        assert metricas["unidade"] == "chunk", (
            "métrica ainda mede por página; recall por chunk é o critério da 6R"
        )

    def test_cobertura_e_formulas_padrao(self, metricas):
        # 40 itens do Estatuto com chunks esperados são o piso avaliável;
        # recall/precision são frações padrão em 0..1, não acerto binário
        # renomeado sem declaração.
        assert metricas["itens_avaliaveis"] >= 40
        assert 0.0 <= metricas["recall_at_k"] <= 1.0
        assert 0.0 <= metricas["precision_at_k"] <= 1.0
        assert metricas["k"] >= 1
        assert isinstance(metricas["itens_sem_hit"], list)

    def test_comando_unico_reproduz_relatorio_json(self):
        """Comando único reproduz o relatório: JSON parseável no stdout."""
        env = dict(os.environ, ANONYMIZED_TELEMETRY="False",
                   NO_PROXY="localhost,127.0.0.1", no_proxy="localhost,127.0.0.1")
        proc = subprocess.run(
            [sys.executable, "-m", "tests.retrieval_metrics"],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=600,
        )
        assert proc.returncode == 0, proc.stderr[-2000:]
        relatorio = json.loads(proc.stdout)
        assert relatorio["unidade"] == "chunk"
        assert relatorio["itens_avaliaveis"] >= 40
        assert relatorio["acl"]["itens_avaliados"] == 5


class TestAclAvaliavel:
    def test_itens_acl_avaliados_sem_vazamento(self, metricas):
        """gs51–gs55 avaliados com documento admin real: viewer não vaza,
        admin recupera (controle positivo — sem ele, 'não vazou' pode ser
        só 'documento não existe')."""
        acl = metricas["acl"]
        assert acl["itens_avaliados"] == 5
        assert acl["vazamentos"] == 0, acl["detalhes"]
        assert acl["admin_recupera"] == 5, acl["detalhes"]
        ids = {d["id"] for d in acl["detalhes"]}
        assert ids == {"gs51", "gs52", "gs53", "gs54", "gs55"}


class TestRecusasAvaliadas:
    def test_fora_de_escopo_e_ambiguos_pela_resposta(self, metricas):
        """Ambíguos e fora de escopo avaliados pela resposta do /query:
        fora de escopo recusa 5/5; ambíguos são reportados com as falhas
        nomeadas, não escondidos."""
        recusas = metricas["recusas"]
        assert recusas["fora_do_escopo"]["itens"] == 5
        assert recusas["fora_do_escopo"]["recusas_corretas"] == 5
        assert recusas["ambiguos"]["itens"] == 5
        assert isinstance(recusas["ambiguos"]["falhas"], list)


class TestSemPlaceholderNemMetricaSimulada:
    def test_scripts_placeholder_removidos(self):
        """run_evals/ragas_evals eram placeholder (distribuição hardcoded,
        bug da variável indice, status placeholder). A 6R os remove;
        RAGAS real é pendência de créditos, registrada — não simulada."""
        for nome in ("run_evals.py", "ragas_evals.py"):
            assert not (ROOT / "tests" / nome).exists(), (
                f"tests/{nome} continua no repo; placeholder de avaliação "
                "não pode coexistir com a 6R concluída"
            )

    def test_errata_do_recall_de_pagina(self):
        """O 0,95 histórico era acerto de página@4 em 40 itens viewer.
        Os documentos têm que dizer isso, não 'recall@4' de chunk."""
        evals = (ROOT / "docs/validation/EVALS_2026-12-26.md").read_text(encoding="utf-8")
        assert "acerto de página" in evals.lower(), (
            "EVALS_2026-12-26.md sem errata: 0,95 continua parecendo recall de chunk"
        )
        checklist = (ROOT / "CHECKLIST.md").read_text(encoding="utf-8")
        assert "recall@4=0.95" not in checklist.replace(" ", ""), (
            "CHECKLIST ainda afirma recall@4=0.95 sem a errata de página"
        )

    def test_nenhum_numero_de_faithfulness_sem_rodada_real(self):
        """Sem créditos de LLM não existe faithfulness medido: nenhum
        documento pode afirmar um número como resultado (alvo/meta pode)."""
        padrao = re.compile(r"faithfulness\s*[:=]\s*0[.,]\d+", re.IGNORECASE)
        alvos = [ROOT / "README.md", ROOT / "CHECKLIST.md"]
        alvos += sorted((ROOT / "docs/validation").glob("*.md"))
        for arquivo in alvos:
            texto = arquivo.read_text(encoding="utf-8", errors="ignore")
            for linha in texto.splitlines():
                if padrao.search(linha) and not re.search(
                    r"alvo|meta|target|>|pendente|bloqueado|não calculad|fixas|stub",
                    linha, re.IGNORECASE
                ):
                    pytest.fail(f"{arquivo.name}: faithfulness afirmado sem rodada real: {linha.strip()}")
