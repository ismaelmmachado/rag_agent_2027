# Contrato issue #38 — Compose seguro por padrão (Zeus, intocável).
# Critério: clone limpo seguindo só o Compose sobe fechado (bind
# 127.0.0.1), exposição pública só por override explícito documentado
# e não ativado, e nenhuma chave de provedor removido (issue #12)
# segue injetada ou documentada como caminho. Variáveis reais
# (APP_TOKENS e gateway Groq) permanecem.
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHAVES_MORTAS = ("OPENROUTER_API_KEY", "OPENAI_API_KEY")
VARIAVEIS_REAIS = (
    "APP_TOKENS",
    "LLM_MODEL",
    "GATEWAY_ENABLED",
    "GROQ_API_KEY",
    "GATEWAY_MODEL",
    "GATEWAY_DAILY_TOKEN_LIMIT",
)


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def _port_mappings(compose):
    """Mapeamentos de porta declarados, com ou sem aspas."""
    mappings = []
    for linha in compose.splitlines():
        m = re.match(r'\s*-\s*"?([\w.:]+:\d+)"?\s*$', linha)
        if m and ":" in m.group(1):
            mappings.append(m.group(1))
    return mappings


class TestBindLoopback:
    def test_unico_mapeamento_e_loopback(self):
        mappings = _port_mappings(_read("docker-compose.yml"))
        assert mappings == ["127.0.0.1:8000:8000"], (
            f"Compose deve publicar só em loopback; mapeamentos: {mappings}")

    def test_sem_publicacao_em_todas_as_interfaces(self):
        compose = _read("docker-compose.yml")
        assert "0.0.0.0" not in compose, \
            "Compose principal publica em todas as interfaces"
        assert '"8000:8000"' not in compose, \
            "Compose principal publica 8000:8000 sem bind"


class TestChavesMortas:
    def test_compose_sem_chaves_de_provedor_removido(self):
        compose = _read("docker-compose.yml")
        presentes = [c for c in CHAVES_MORTAS if c in compose]
        assert not presentes, \
            f"Compose injeta chave morta (issue #12): {presentes}"

    def test_env_example_e_docs_sem_chaves_mortas_como_caminho(self):
        for rel in (".env.example", "MANUAL.md", "README.md"):
            texto = _read(rel)
            presentes = [c for c in CHAVES_MORTAS if c in texto]
            assert not presentes, f"{rel} documenta chave morta: {presentes}"


class TestVariaveisReais:
    def test_compose_mantem_variaveis_reais(self):
        compose = _read("docker-compose.yml")
        faltando = [v for v in VARIAVEIS_REAIS if v not in compose]
        assert not faltando, f"Compose sem variáveis reais: {faltando}"

    def test_env_example_mantem_variaveis_reais(self):
        env = _read(".env.example")
        faltando = [v for v in VARIAVEIS_REAIS
                    if not re.search(rf"^{v}=", env, flags=re.MULTILINE)]
        assert not faltando, f".env.example sem variáveis reais: {faltando}"


class TestOverridePublicoExplicito:
    def test_exemplo_de_override_existe_e_nao_e_automatico(self):
        exemplo = ROOT / "docker-compose.public.example.yml"
        assert exemplo.exists(), \
            "override público de exemplo ausente (docker-compose.public.example.yml)"
        assert not (ROOT / "docker-compose.override.yml").exists(), (
            "docker-compose.override.yml é carregado automaticamente; "
            "exposição pública não pode nascer ativada")
        texto = exemplo.read_text(encoding="utf-8")
        assert "!override" in texto, \
            "override de exemplo deve substituir ports (!override), não somar"
        assert "0.0.0.0:8000:8000" in texto, \
            "override de exemplo sem o mapeamento público explícito"

    def test_manual_documenta_fechado_por_padrao_e_override(self):
        manual = _read("MANUAL.md")
        for trecho in ("docker compose up", "127.0.0.1:8000:8000",
                       "docker-compose.public.example.yml"):
            assert trecho in manual, f"MANUAL sem instrução Docker: {trecho}"

    def test_readme_documenta_bind_loopback_no_docker(self):
        readme = _read("README.md")
        assert "127.0.0.1" in readme, \
            "README não declara o bind loopback do Compose"
