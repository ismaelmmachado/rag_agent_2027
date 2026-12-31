# Contrato Etapa 1R — verdade documental completa (Zeus, intocável).
# Critério: README, CHECKLIST, PENDING_INPUTS, DEFINICAO_DE_PRONTO e
# AGENTS.md descrevem o mesmo sistema que o código executa pós-10R,
# com números atuais, limites honestos e nenhuma alegação sem evidência.
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class TestReadmeVerdadeiro:
    def test_readme_sem_estado_pre_correcao(self):
        readme = _read("README.md")
        proibidas = [
            "caminho principal ainda não está ligado",
            "retorna uma resposta stub",
            "Aceita qualquer token",
            "Golden set é placeholder",
            "Estatísticas no `/query` são fixas",
            "30 passed",
            "não usado pela API",
        ]
        presentes = [p for p in proibidas if p in readme]
        assert not presentes, f"README com estado pré-correção: {presentes}"

    def test_readme_com_numeros_e_limites_atuais(self):
        readme = _read("README.md")
        for trecho in ("0,575", "0,14375", "5/5", "1/5", "protótipo educacional",
                       "issue #12", "204 passed"):
            assert trecho in readme, f"README sem número/limite atual: {trecho}"

    def test_readme_declara_limite_do_check_readme(self):
        readme = _read("README.md").lower()
        assert "check_readme.py" in readme
        assert "não verifica" in readme, \
            "README não declara o limite semântico do check_readme.py"


class TestChecklistEPending:
    def test_checklist_sem_contagens_e_itens_mortos(self):
        checklist = _read("CHECKLIST.md")
        proibidas = ["30 passed", "69 passed", "Etapa 10 — Instalação limpa e CI — pendente",
                     "tests/run_evals.py` existe", "18 dependências",
                     "PDF atual tem 1 chunk"]
        presentes = [p for p in proibidas if p in checklist]
        assert not presentes, f"CHECKLIST divergente: {presentes}"
        assert "Etapa 10R" in checklist and "Etapa 1R" in checklist

    def test_pending_inputs_com_todos_os_inputs_humanos(self):
        pending = _read("PENDING_INPUTS.md")
        proibidas = ["30 passed", "cobertura 85%", "18 dependências",
                     "Única ação humana necessária", "Golden Set 50 itens"]
        presentes = [p for p in proibidas if p in pending]
        assert not presentes, f"PENDING_INPUTS divergente: {presentes}"
        for trecho in ("55 itens", "Corpus maior", "issue #12", "produção"):
            assert trecho in pending, f"PENDING_INPUTS sem input humano: {trecho}"


class TestDefinicaoEProtocolo:
    def test_definicao_de_pronto_fechada_com_evidencia(self):
        definicao = _read("docs/DEFINICAO_DE_PRONTO.md")
        assert "- [ ] **Documentação só afirma o que o código faz.**" not in definicao
        assert "ETAPA1R_RELATORIO.md" in definicao

    def test_agents_reflete_conducao_atual(self):
        agents = _read("AGENTS.md")
        assert "Zeus conduz" in agents, "AGENTS.md não registra a condução de Zeus"
        assert "somente leitura" in agents
        assert "Agente executor:** implementa a etapa" not in agents


class TestRelatorio:
    def test_relatorio_1r_existe_com_seis_secoes(self):
        rel = ROOT / "docs" / "validation" / "ETAPA1R_RELATORIO.md"
        assert rel.exists(), "relatório da 1R ausente"
        texto = rel.read_text(encoding="utf-8")
        for secao in ("Concluído", "Evidência", "Não concluído", "Bloqueios",
                      "Decisões", "Próximo passo"):
            assert secao in texto, f"relatório sem seção {secao}"


class TestGuardas:
    def test_golden_set_tem_55_itens(self):
        itens = json.loads(_read("data/golden_set.json"))
        assert len(itens) == 55

    def test_definicao_mantem_metricas_e_limite_honesto(self):
        definicao = _read("docs/DEFINICAO_DE_PRONTO.md")
        for trecho in ("0,575", "0,14375", "protótipo educacional",
                       "não pronto para cliente"):
            assert trecho in definicao
