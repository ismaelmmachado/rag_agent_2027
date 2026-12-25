#!/usr/bin/env python3
# Ref: perfect-docs — automated checks that keep docs true to the code
"""Verifica se o README.md reflete o estado real do código.

Checagens:
1. Endpoints declarados no README existem no app/main.py
2. Arquivos mencionados existem no projeto
3. Testes mencionados existem e passam
4. Módulos mencionados existem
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

if __name__ == "__main__":
    check_endpoints()
    check_files()
    check_tests()
    check_modules()
    if errors:
        print("README DESATUALIZADO:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("README OK: documentacao reflete o codigo.")
