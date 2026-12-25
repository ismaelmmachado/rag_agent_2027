
---

## Documento 3: `DATA_MODEL.md` (Os 4 Contextos)

```markdown
# DATA_MODEL.md — Enriquecimento de Metadados

Para evitar falhas de deployment agêntico, cada chunk DEVE conter o seguinte schema JSON em seus metadados (`doc.metadata`).

## Schema Obrigatório do Chunk
```json
{
  "chunk_id": "uuid",
  "content": "texto extraido...",
  "source_file": "documento.pdf",
  "page_number": 12,
  
  "context_semantic": {
    "domain": "financeiro|juridico|rh|geral",
    "entity_types": ["empresa", "data", "valor"],
    "synonyms": ["faturamento", "receita bruta"]
  },
  "context_temporal": {
    "valid_from": "2025-01-01",
    "valid_until": "2026-12-31",
    "freshness_score": 0.95,
    "is_latest_version": true
  },
  "context_operational": {
    "source_quality_score": 1.0,
    "extraction_method": "pypdf",
    "is_verified": true
  },
  "context_political": {
    "allowed_roles": ["admin", "analyst", "viewer"],
    "classification": "internal|confidential|public",
    "compliance_tags": ["LGPD", "GDPR"]
  }
}