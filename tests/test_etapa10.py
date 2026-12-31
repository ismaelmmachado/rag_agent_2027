# Contrato Etapa 10R — clone limpo/CI/ambiente (Zeus, intocável).
# Critério: clone limpo seguindo só o README sobe a API e responde /query
# autenticado sem 401 surpresa; dependências declaradas e enxutas;
# .env.example e Compose com as variáveis que o código lê.
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def _env_keys():
    keys = set()
    for line in _read(".env.example").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([A-Z_][A-Z0-9_]*)=", line)
        if m:
            keys.add(m.group(1))
    return keys


def _code_env_vars():
    vars_ = set()
    for py in (ROOT / "app").rglob("*.py"):
        vars_ |= set(re.findall(r'os\.getenv\("([A-Z_][A-Z0-9_]*)"', py.read_text(encoding="utf-8")))
    return vars_


class TestEnvExample:
    def test_env_example_cobre_variaveis_do_codigo(self):
        faltando = _code_env_vars() - _env_keys()
        assert not faltando, f".env.example sem variáveis lidas pelo código: {sorted(faltando)}"

    def test_env_example_tem_app_tokens_e_llm_model(self):
        keys = _env_keys()
        assert "APP_TOKENS" in keys
        assert "LLM_MODEL" in keys


class TestCompose:
    def test_compose_injeta_variaveis_do_codigo(self):
        compose = _read("docker-compose.yml")
        for var in ("APP_TOKENS", "LLM_MODEL", "GATEWAY_ENABLED",
                    "GROQ_API_KEY", "GATEWAY_MODEL",
                    "GATEWAY_DAILY_TOKEN_LIMIT"):
            assert var in compose, f"docker-compose.yml não injeta {var}"


class TestDependenciasEnxutas:
    def test_sem_codigo_morto_llm_config(self):
        assert not (ROOT / "app" / "llm_config.py").exists(), \
            "app/llm_config.py morto (ninguém importa) segue no repo"

    def test_sem_pacote_openrouter_orfao(self):
        req = _read("requirements.txt").lower()
        assert "openrouter" not in req, "pacote openrouter órfão no requirements.txt"


class TestReadmeExecutavel:
    def test_readme_configura_token_antes_do_query(self):
        readme = _read("README.md")
        assert "APP_TOKENS" in readme, "README não configura APP_TOKENS"
        assert ".env.example" in readme, "README não manda copiar .env.example"

    def test_readme_usa_python_m_pytest(self):
        readme = _read("README.md")
        assert "python -m pytest" in readme, \
            "README manda pytest direto, que quebra a coleta (ModuleNotFoundError: app)"


class TestRelatorio:
    def test_relatorio_10r_existe(self):
        rel = ROOT / "docs" / "validation" / "ETAPA10R_RELATORIO.md"
        assert rel.exists(), "relatório da 10R ausente"
        texto = rel.read_text(encoding="utf-8")
        for secao in ("Concluído", "Evidência", "Não concluído", "Bloqueios", "Decisões", "Próximo passo"):
            assert secao in texto, f"relatório sem seção {secao}"


class TestGuardas:
    def test_ci_roda_python_m_pytest_e_check_readme(self):
        ci = _read(".github/workflows/ci.yml")
        assert "python -m pytest" in ci
        assert "check_readme.py" in ci

    def test_requirements_tem_pins_criticos(self):
        req = _read("requirements.txt")
        assert "numpy==" in req
        assert "tokenizers==0.23.3" in req
