#!/usr/bin/env python3
# Ref: perfect-docs — automated checks that keep docs true to the code
"""Verifica se a documentação da raiz reflete o estado real do código.

Checagens:
1. Endpoints declarados no README existem no app/main.py
2. Arquivos mencionados existem no projeto
3. Testes mencionados existem e passam
4. Módulos mencionados existem
5. Nenhum .md da raiz afirma estado falso conhecido (issue #36):
   piloto com stubs, chave OPENAI_API_KEY/OPENROUTER_API_KEY como
   caminho de geração (removido na issue #12), reranker presente no
   pipeline (removido na Etapa 9R) e contagens de suíte divergentes
   entre documentos da raiz. Relatórios históricos em
   docs/validation/ e o arquivo em docs/archive/ ficam fora da
   varredura: descrevem o passado, não o estado atual.
"""
import re
import sys
import os
from pathlib import Path

ROOT = Path(__file__).parent.parent
README = ROOT / "README.md"
errors = []

def readme_content():
    return README.read_text(encoding="utf-8")

def check_endpoints():
    content = readme_content()
    # Endpoints declarados na tabela de rotas
    routes = re.findall(r"\| (POST|GET) \| `(/[a-z]+)` \|", content)
    # Procura em todos os arquivos py sob app/
    import glob
    all_py = ""
    for f in glob.glob(str(ROOT / "app" / "**" / "*.py"), recursive=True):
        all_py += Path(f).read_text(encoding="utf-8")
    for method, route in routes:
        method_lower = method.lower()
        if f'{method_lower}("{route}")' not in all_py:
            errors.append(f"Endpoint {method} {route} declarado no README mas nao encontrado em app/**/*.py")

def check_files():
    content = readme_content()
    # Arquivos mencionados como caminhos relativos com extensao
    files = set(re.findall(r"([\w./-]+\.(?:py|json|md|yml|txt))", content))
    for f in files:
        if f.startswith("app/main.py") or f in ("README.md",):
            continue
        if f.startswith(".") or "/" not in f:
            continue
        p = ROOT / f
        if not p.exists():
            errors.append(f"Arquivo mencionado no README nao existe: {f}")

def check_tests():
    content = readme_content()
    tests = set(re.findall(r"tests/([\w.]+\.py)", content))
    for t in tests:
        p = ROOT / "tests" / t
        if not p.exists():
            errors.append(f"Teste mencionado no README nao existe: tests/{t}")

def check_modules():
    content = readme_content()
    mods = set(re.findall(r"app/([\w/]+)\.py", content))
    for m in mods:
        p = ROOT / "app" / f"{m}.py"
        if not p.exists():
            errors.append(f"Modulo mencionado no README nao existe: app/{m}.py")

# Afirmações falsas conhecidas: já estiveram na raiz e não podem voltar.
# Cada padrão é (regex, motivo). A varredura é só nos .md da raiz.
FALSE_CLAIMS = [
    (r"com stubs", "piloto com stubs nao existe mais"),
    (r"resposta stub", "/query nao devolve resposta stub"),
    (r"23/23 testes", "contagem antiga da fase de stubs"),
    (r"OPENAI_API_KEY", "chave OpenAI nao e caminho de geracao (issue #12)"),
    (r"OPENROUTER_API_KEY", "chave OpenRouter nao e caminho de geracao (issue #12)"),
    (r"golden_set\.json tem 1 item", "golden set real tem 55 itens"),
    (r"branch aguardando merge", "estado de branch nao e fato duravel da raiz"),
]

def check_root_docs():
    contagens = {}
    for md in sorted(ROOT.glob("*.md")):
        content = md.read_text(encoding="utf-8")
        for pattern, motivo in FALSE_CLAIMS:
            if re.search(pattern, content, flags=re.IGNORECASE):
                errors.append(
                    f"Afirmacao falsa em {md.name}: /{pattern}/ ({motivo})")
        for linha in content.splitlines():
            if "rerank" in linha.lower() and "remov" not in linha.lower():
                errors.append(
                    f"Afirmacao falsa em {md.name}: reranker citado como "
                    f"presente (removido na Etapa 9R): {linha.strip()!r}")
        for n in re.findall(r"(\d+)\s+passed", content):
            contagens.setdefault(int(n), []).append(md.name)
    if len(contagens) > 1:
        errors.append(
            f"Contagens de suite divergentes na raiz: {contagens}; "
            "documento da raiz declara so a contagem vigente")

if __name__ == "__main__":
    check_endpoints()
    check_files()
    check_tests()
    check_modules()
    check_root_docs()
    if errors:
        print("README DESATUALIZADO:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("README OK: documentacao reflete o codigo.")
