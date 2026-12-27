---
name: Etapa
about: Etapa do plano de correção, executada pelo agente executor e revisada por Zeus
title: "Etapa <N> — <nome>"
---

## Contexto

<!-- Por que esta etapa existe, o que está quebrado ou faltando hoje, com evidência. -->

## Base

- Branch de partida: <!-- ex.: zeus/consolidacao ou master -->
- Estado esperado da suíte antes de codar: <!-- ex.: 85 passed, 1 skipped, 10 failed (testes-contrato desta etapa) -->
- Se o estado divergir do esperado: parar e reportar nesta issue antes de implementar.

## Critério de aceite

<!-- Lista verificável do que precisa ser verdade para a etapa ser aprovada. -->

- [ ]

## Testes-contrato

<!-- Arquivos de teste escritos por Zeus. Intocáveis: alterar assert reprova a etapa. -->

## Fora de escopo

<!-- O que explicitamente não entra nesta etapa. -->

## Entrega

- Branch da etapa a partir da base acima, commit próprio nomeando a etapa.
- Relatório `docs/validation/ETAPA<N>_RELATORIO.md` com as seis seções do AGENTS.md.
- PR referenciando esta issue, CI rodando, e parada para validação de Zeus. Sem merge na `master`.
