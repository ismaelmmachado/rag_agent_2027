# Etapa 6R — Estado real (não executada)

> Reescrito no saneamento da branch `etapa-7r` (inversão de papéis,
> 2026-12-26). A versão anterior deste relatório afirmava conclusões que o
> código não sustenta; ela foi substituída por este estado honesto. A Etapa
> 6R **não foi executada** e segue na fila, depois das ressalvas da 4R e da
> 5R, conforme o plano em `docs/validation/rag-agent-2027-plano-correcao.md`.

## O que existe hoje (trabalho parcial, declarado como parcial)

- `tests/validate_golden_set.py`: script avulso que valida schema, IDs únicos
  e ausência de "TODO" no golden set. Roda manualmente
  (`python3 tests/validate_golden_set.py` → "Golden set válido") mas **não
  está integrado à suíte** — nenhum teste o invoca. Mantido como trabalho
  parcial aproveitável para a 6R; integrá-lo à suíte é parte da etapa.
- `data/documento_admin_teste.pdf`: documento admin de teste já usado pela
  Etapa 3 para provar ACL via API. Não é, por si só, avaliação dos itens de
  ACL do golden set.

## O que NÃO existe / não foi feito

- **Métricas por chunk:** `tests/retrieval_metrics.py` continua medindo por
  **página** (compara `source`+`page_number`), só sobre itens do Estatuto
  como viewer. Qualquer número dele é acerto de página@k, não recall por
  chunk. A errata do "recall@4=0.95" ainda não foi feita nos documentos.
- **Itens de ACL do golden set (gs51–gs55):** não avaliados; os documentos
  admin referenciados não estão no corpus de avaliação.
- **Ambíguos e fora de escopo:** não avaliados pela resposta do `/query`.
- **Scripts placeholder:** `tests/run_evals.py` (distribuição hardcoded, bug
  da variável `indice`, retorno placeholder) e `tests/ragas_evals.py`
  **continuam no repositório**. Removê-los ou reescrevê-los é parte da 6R.
- **RAGAS real / faithfulness:** pendência de input humano (créditos de LLM),
  registrada, não simulada.

## Decisões do saneamento

- `tests/validate_golden_set.py`: **manter** como parcial declarado acima.
- `tests/ingest_admin.py`: **removido** — script solto em `tests/`, sem
  assert e sem coleta pelo pytest, que servia como falsa evidência de ACL.
  A prova de ACL válida hoje é a da Etapa 3 via API.

## Próximo passo proposto

Executar a 6R na ordem do plano (após 7R saneada, ressalvas da 4R e 5R):
validador rodando em teste, métricas por chunk com fórmula padrão e errata,
ACL avaliável com documento admin, ambíguos/fora de escopo via `/query`,
remoção dos placeholders e comando único que reproduz o relatório.
