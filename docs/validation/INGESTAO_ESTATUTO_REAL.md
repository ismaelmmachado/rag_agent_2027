# Ingestão do PDF real — Estatuto da IPI do Brasil

Data: 2026-12-26 · Ref: Etapa 2 do plano (dado real antes de validação) + pendência #3 do PENDING_INPUTS

## Documento

- Arquivo: `data/Estatuto da IPI do Brasil.pdf` (126.562 bytes)
- Conteúdo: Estatuto da Igreja Presbiteriana Independente do Brasil
- 5 páginas, 14.124 caracteres, texto extraível em 100% das páginas (sem OCR necessário)

## Ingestão registrada

```
from app.ingestion.loader import load_pdf
chunks = load_pdf("data/Estatuto da IPI do Brasil.pdf")
→ 203 chunks gerados (chunking por linha, pypdf direto, sem fallback)
```

## Retrieval sobre corpus real (amostra manual, user_role=viewer)

| Pergunta | Top-3 retornado |
|---|---|
| "Quando a igreja foi organizada?" | ✓ chunk relevante no rank 3 ("inscrito sob o número 507... registro de 1917") — mas chunks irrelevantes de dissolução ranqueiam antes |
| "Qual a natureza da igreja?" | chunks parcialmente relevantes (assembleia, código eleitoral) — Art. 1º não no top-3 |
| "Como funciona a assembleia geral?" | chunks de assembleia retornados |

## Observações honestas

1. **Retrieval funcional mas impreciso**: BM25 puro ranqueia por sobreposição lexical; a fusão denso+BM25 real (Etapa 4 do plano) deve melhorar a ordem — sintoma exatamente como diagnosticado no plano ("busca densa é consultada e descartada").
2. **Os chunks curtos por linha** fragmentam artigos (Art. 1º espalhado em 5 chunks) — a Etapa 5 (chunking por estrutura) corrige.
3. **Todos os chunks nascem com `allowed_roles` padrão** — sem classificação por documento real (Etapa 5 corrige com metadado explícito de ingestão).

## Suíte após ingestão (nada quebrou)

```
python3 -m pytest tests/ -q
→ 38 passed, 1 skipped
```
