# Fase 2 — Ingestão real

Data: 2026-12-25

## 1. PDF real (sintético difícil)

**Mudança:** `data/documento_exemplo.pdf` substituído (stub de 15 bytes → PDF real de 1987 bytes gerado com reportlab) contendo:
- Título repetido (cabeçalho)
- Tabela com 3 colunas
- Rodapé
- Texto contínuo

## 2. Loader real (pypdf direto, sem fallback stub)

**Mudança:** `app/ingestion/loader.py` troca `PyPDFLoader` (deprecated) por `pypdf.PdfReader` direto. Fallback stub silencioso removido — PDF inválido agora falha alto (`FileNotFoundError` se ausente).

## 3. Ingestão registrada

- Páginas: 1
- Chunks gerados: 1 (1 por página, texto não-vazio)
- Chunks rejeitados por falta de `allowed_roles`: 0 (schema padrão aplicado)
