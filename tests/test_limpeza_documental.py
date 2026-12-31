"""Contrato da etapa 2 da autoanalise 2026-12-31 (issue #36): limpeza
documental com check estendido na raiz.

Publicado antes de qualquer correcao e intocavel durante a etapa.
Falha na base c4485f0 pelos motivos certos: 7 .md falsos na raiz,
plano de correcao duplicado, reports/evals.json placeholder e
check_readme.py cobrindo so o README.
"""
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent

ARQUIVADOS = [
    "IMPROVEMENTS.md",
    "PHASE_0_ALIGNMENT.md",
    "PREFLIGHT_REPORT.md",
    "DEPLOYMENT_CHURCH.md",
    "ORCHESTRATION_PI_DEV.md",
]

# docker-compose.yml e a etapa seguinte: byte a byte igual ao da base.
COMPOSE_SHA256_BASE = (
    "7a18d656f0aeaf3c5d1d7ee48c7922e6c0548585ab346800c674139d1114864b"
)


def _root_mds():
    return sorted(ROOT.glob("*.md"))


class TestArquivados:
    @pytest.mark.parametrize("nome", ARQUIVADOS)
    def test_fora_da_raiz_e_arquivado_com_banner(self, nome):
        assert not (ROOT / nome).exists(), f"{nome} continua na raiz"
        arquivado = ROOT / "docs" / "archive" / nome
        assert arquivado.exists(), f"{nome} nao foi arquivado em docs/archive/"
        cabecalho = arquivado.read_text(encoding="utf-8")[:600]
        assert "ARQUIVADO" in cabecalho, f"{nome} arquivado sem banner"

    def test_indice_do_arquivo_lista_os_arquivados(self):
        indice = ROOT / "docs" / "archive" / "README.md"
        assert indice.exists(), "docs/archive/README.md (indice) nao existe"
        texto = indice.read_text(encoding="utf-8")
        for nome in ARQUIVADOS:
            assert nome in texto, f"indice do arquivo nao lista {nome}"


class TestCorrigidosNaRaiz:
    def test_cases_sem_reranker_nem_hitl_no_caminho_real(self):
        texto = (ROOT / "CASES.md").read_text(encoding="utf-8")
        baixo = texto.lower()
        assert "rerank" not in baixo, "CASES.md ainda cita reranker removido"
        assert "pending_hitl" not in baixo, "CASES.md promete HITL fora do /query"
        assert "improvements" not in baixo, "CASES.md referencia doc arquivado"
        assert "acl" in baixo and "recusa" in baixo

    def test_glossary_com_termos_reais(self):
        texto = (ROOT / "GLOSSARY.md").read_text(encoding="utf-8")
        assert len(texto) > 800, "GLOSSARY.md continua vazio de conteudo"
        baixo = texto.lower()
        for termo in ("acl", "classe de sensibilidade", "golden set",
                      "recall@4", "gateway", "fallback", "quarentena"):
            assert termo in baixo, f"GLOSSARY.md sem o termo {termo!r}"


class TestFonteUnicaEPlaceholder:
    def test_plano_de_correcao_em_fonte_unica(self):
        canonico = ROOT / "docs" / "rag-agent-2027-plano-correcao.md"
        copia = ROOT / "docs" / "validation" / "rag-agent-2027-plano-correcao.md"
        assert canonico.exists(), "plano canonico em docs/ nao existe"
        assert not copia.exists(), "copia duplicada em docs/validation/ continua"
        texto = canonico.read_text(encoding="utf-8")
        assert "2026-12-26" in texto, "conteudo canonico nao e a versao mais nova"
        assert "histórico" in texto[:600].lower(), "plano sem banner de historico"

    def test_reports_evals_placeholder_apagado(self):
        assert not (ROOT / "reports" / "evals.json").exists()


class TestRaizSemAfirmacoesFalsas:
    def test_sem_chave_openai_ou_openrouter_como_caminho(self):
        for md in _root_mds():
            texto = md.read_text(encoding="utf-8")
            for chave in ("OPENAI_API_KEY", "OPENROUTER_API_KEY"):
                assert chave not in texto, f"{md.name} manda usar {chave}"

    def test_sem_piloto_com_stubs(self):
        for md in _root_mds():
            baixo = md.read_text(encoding="utf-8").lower()
            assert "com stubs" not in baixo, f"{md.name} afirma piloto com stubs"
            assert "resposta stub" not in baixo, f"{md.name} afirma resposta stub"

    def test_reranker_so_como_removido(self):
        for md in _root_mds():
            for linha in md.read_text(encoding="utf-8").splitlines():
                if "rerank" in linha.lower():
                    assert "remov" in linha.lower(), (
                        f"{md.name}: reranker citado como presente: {linha!r}")

    def test_contagens_de_suite_consistentes_na_raiz(self):
        contagens = {}
        for md in _root_mds():
            for n in re.findall(r"(\d+)\s+passed", md.read_text(encoding="utf-8")):
                contagens.setdefault(int(n), []).append(md.name)
        assert contagens, "nenhuma contagem de suite declarada na raiz"
        assert len(contagens) == 1, f"contagens divergentes na raiz: {contagens}"


def _esqueleto(tmp_path):
    """Copia minima do repo para rodar check_readme.py isolado."""
    for md in _root_mds():
        shutil.copy(md, tmp_path / md.name)
    (tmp_path / "scripts").mkdir()
    shutil.copy(ROOT / "scripts" / "check_readme.py",
                tmp_path / "scripts" / "check_readme.py")
    for py in (ROOT / "app").rglob("*.py"):
        destino = tmp_path / py.relative_to(ROOT)
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(py, destino)
    (tmp_path / "docs" / "validation").mkdir(parents=True)
    # Arquivos mencionados no README precisam existir para o check base.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for caminho in set(re.findall(r"([\w./-]+\.(?:py|json|md|yml|txt))", readme)):
        if "/" in caminho and not caminho.startswith("."):
            destino = tmp_path / caminho
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.touch(exist_ok=True)
    return tmp_path


def _rodar_check(cwd):
    return subprocess.run(
        [sys.executable, "scripts/check_readme.py"],
        cwd=cwd, capture_output=True, text=True, timeout=60)


class TestCheckEstendido:
    def test_check_verde_no_repo(self):
        resultado = _rodar_check(ROOT)
        assert resultado.returncode == 0, resultado.stdout + resultado.stderr

    @pytest.mark.parametrize("injecao", [
        "\nEstado atual: piloto estável com stubs (23/23 testes).\n",
        "\nConfigure OPENAI_API_KEY no .env para gerar respostas.\n",
        "\nConfigure OPENROUTER_API_KEY no .env para gerar respostas.\n",
        "\nPipeline: retrieval híbrido → reranker → LLM.\n",
        "\nSuíte atual: 999 passed, 1 skipped.\n",
    ])
    def test_check_vermelho_com_afirmacao_falsa_na_raiz(self, tmp_path, injecao):
        base = _esqueleto(tmp_path)
        assert _rodar_check(base).returncode == 0, "esqueleto deveria passar"
        alvo = base / "CASES.md"
        alvo.write_text(alvo.read_text(encoding="utf-8") + injecao,
                        encoding="utf-8")
        resultado = _rodar_check(base)
        assert resultado.returncode != 0, (
            f"check nao pegou afirmacao falsa na raiz: {injecao!r}")

    def test_check_ignora_relatorio_historico_em_validation(self, tmp_path):
        base = _esqueleto(tmp_path)
        historico = base / "docs" / "validation" / "RELATORIO_ANTIGO.md"
        historico.write_text(
            "# Relatorio historico\n\nPiloto com stubs, OPENAI_API_KEY, "
            "reranker no pipeline, 23 passed.\n", encoding="utf-8")
        resultado = _rodar_check(base)
        assert resultado.returncode == 0, (
            "check quebrou relatorio historico: "
            + resultado.stdout + resultado.stderr)


class TestForaDeEscopo:
    def test_docker_compose_intocado(self):
        digest = hashlib.sha256(
            (ROOT / "docker-compose.yml").read_bytes()).hexdigest()
        assert digest == COMPOSE_SHA256_BASE, (
            "docker-compose.yml mudou; e a etapa seguinte")
