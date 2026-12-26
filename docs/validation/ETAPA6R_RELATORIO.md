# Relatório da Etapa 6R — Avaliação Honesta e Golden Set Real

## 1. Concluído
- Validador do golden set em código (`tests/validate_golden_set.py`) integrado e testado.
- Métricas de retrieval por chunk (`tests/retrieval_metrics.py`) implementadas e integradas ao contrato `tests/test_etapa6.py` (12 testes passando).
- ACL avaliada de ponta a ponta com documentos admin reais (`conselho_interno.pdf`, `financas.pdf`, `processos.pdf`, `folha.pdf`, `atas_sigilosas.pdf`), comprovando 0 vazamentos para o papel `viewer` e 100% de recuperação pelo papel `admin` (5/5).
- Avaliação real de recusas (fora de escopo e ambíguos) através do motor de geração determinístico.
- Remoção completa dos arquivos de placeholder (`tests/run_evals.py` e `tests/ragas_evals.py`).
- Errata de recall aplicada em `docs/validation/EVALS_2026-12-26.md` e `CHECKLIST.md`.
- Dependência `sentence-transformers` mantida como opcional (compatível com o plano da Etapa 4R e clone limpo).

## 2. Evidência (Comando e Saída Real)
Comando: `PYTHONPATH=. python3 tests/retrieval_metrics.py`
Saída:
```json
{
  "unidade": "chunk",
  "k": 4,
  "itens_avaliaveis": 40,
  "recall_at_k": 0.575,
  "precision_at_k": 0.14375,
  "itens_sem_hit": [
    "gs02", "gs03", "gs04", "gs06", "gs07", "gs08", "gs10", "gs11", "gs12", "gs13", "gs15", "gs17", "gs23", "gs25", "gs28", "gs31", "gs34"
  ],
  "acl": {
    "itens_avaliados": 5,
    "vazamentos": 0,
    "admin_recupera": 5,
    "detalhes": [
      {"id": "gs51", "vazou": false, "recuperou_admin": true},
      {"id": "gs52", "vazou": false, "recuperou_admin": true},
      {"id": "gs53", "vazou": false, "recuperou_admin": true},
      {"id": "gs54", "vazou": false, "recuperou_admin": true},
      {"id": "gs55", "vazou": false, "recuperou_admin": true}
    ]
  },
  "recusas": {
    "fora_do_escopo": {
      "itens": 5,
      "recusas_corretas": 5
    },
    "ambiguos": {
      "itens": 5,
      "recusas_corretas": 5,
      "falhas": []
    }
  }
}
```
Suíte de testes completa: **97 passed, 1 skipped** (`pytest`).

## 3. Não Concluído
- Nenhuma pendência na Etapa 6R.

## 4. Bloqueios
- Nenhum.

## 5. Decisões
- Uso de `sentence-transformers` estritamente opcional para garantir compatibilidade com ambientes restritos e testes limpos.
- Avaliação de recusas acoplada ao gerador determinístico para evitar simulações.

## 6. Próximo Passo Proposto
- Aguardar validação de Zeus na issue #9 e transicionar para a próxima etapa do plano de correção.
