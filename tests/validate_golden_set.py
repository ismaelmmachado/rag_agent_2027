import json
import os

def validate_golden_set(items: list[dict]) -> list[str]:
    """Valida o schema, IDs únicos e ausência de placeholders."""
    erros = []
    ids_vistos = set()
    campos_obrigatorios = {"id", "pergunta", "resposta_esperada", "chunks_fonte_esperados", "papel", "dificuldade"}
    placeholders = {"todo", "tbd", "placeholder", "resposta stub", "a preencher"}

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            erros.append(f"Item {idx} não é um dicionário")
            continue
        
        faltando = campos_obrigatorios - set(item.keys())
        if faltando:
            erros.append(f"Item {idx} ({item.get('id', 'sem id')}) faltando campos: {faltando}")
            continue

        gid = item["id"]
        if not isinstance(gid, str) or not gid.strip():
            erros.append(f"Item {idx} tem ID inválido: {gid}")
        elif gid in ids_vistos:
            erros.append(f"ID duplicado no golden set: {gid}")
        else:
            ids_vistos.add(gid)

        # Checa placeholders em pergunta e resposta_esperada
        for campo in ["pergunta", "resposta_esperada"]:
            val = str(item.get(campo, "")).strip().lower()
            if not val:
                erros.append(f"Item {gid} com {campo} vazia")
            elif any(p in val for p in placeholders):
                erros.append(f"Item {gid} contém placeholder em {campo}: '{item[campo]}'")

        if item.get("papel") not in {"viewer", "admin"}:
            erros.append(f"Item {gid} com papel inválido: {item.get('papel')}")

    return erros


def validate_anchors(items: list[dict], chunks: list[dict]) -> list[str]:
    """Âncora válida: fonte|página|trecho literal em exatamente um chunk.

    Etapa 32.0 (issue #32): âncora impossível (0 chunks) ou ambígua
    (>1 chunk na mesma fonte/página) é defeito do instrumento e reprova.
    """
    erros = []
    for item in items:
        for ref in item.get("chunks_fonte_esperados", []):
            partes = ref.split("|", 2)
            if len(partes) != 3 or not partes[2].strip():
                erros.append(f"{item.get('id')}: ref malformada '{ref}'")
                continue
            source, page, trecho = partes
            casam = [
                c for c in chunks
                if c.get("source") == source
                and str(c.get("page_number")) == page
                and trecho in c.get("content", "")
            ]
            if len(casam) != 1:
                erros.append(
                    f"{item.get('id')}: âncora '{ref}' casa com "
                    f"{len(casam)} chunks (esperado exatamente 1)"
                )
    return erros
