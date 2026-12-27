# AGENTS.md

## Agent skills

### Issue tracker

Issues and specs for this repo live as GitHub issues. See `docs/agents/issue-tracker.md`.

### Triage labels

The skills use five canonical triage roles. See `docs/agents/triage-labels.md`.

### Manutenção do README

Antes de declarar qualquer fase/tarefa concluída, rode `python3 scripts/check_readme.py`. Se falhar, corrija o README ou o código antes de continuar.

### Domain docs

Single-context: one `GLOSSARY.md` at the repo root plus `docs/adr/` for architecture decision records. See `docs/agents/domain.md`.

## Protocolo de trabalho

Este repositório é conduzido por Zeus, com o GitHub como fonte única de
verdade: issue, branch, PR e CI. Não existe instrução válida fora da issue
da etapa.

### Papéis

- **Zeus conduz o projeto** (decisão de Isma em 2026-12-27): define o
  critério de pronto, escreve os testes-contrato que falham antes do código,
  executa a etapa com checkpoints, reproduz a suíte e reporta com evidência.
- **Outro agente:** valida pontos específicos somente leitura, quando
  necessário; não implementa nem faz merge.
- **Isma (dono):** aprova cada etapa e o merge. Nada entra na `master` sem
  aprovação dele.

### Fluxo

1. Zeus abre a issue da etapa com contexto, base, estado esperado da suíte e critério de aceite, e publica a branch só com os testes-contrato.
2. A execução confirma o estado esperado da suíte antes de codar. Divergiu, para e reporta na issue — não implementa sobre base errada.
3. Um commit por bloqueante, com push imediato e checkpoint na issue; PR draft aberto no início para o CI rodar a cada push.
4. Fechamento com suíte completa verde, relatório de seis seções e CI verde no commit final.
5. Isma aprova; merge preservando os commits por etapa; branch da etapa apagada após o merge.

### Regras

- Uma etapa por vez. Commit próprio nomeando a etapa, sem misturar duas etapas num commit.
- **Testes-contrato são intocáveis durante a execução da etapa**, inclusive por Zeus. Alterar, remover ou enfraquecer um assert reprova a etapa; contrato errado se corrige em decisão registrada, nunca em silêncio.
- Nenhuma métrica de stub, placeholder ou simulada. Número sem comando reproduzível não entra em relatório nem em documentação.
- Componente fora do caminho real não conta como entregue.
- Relatório da etapa em `docs/validation/ETAPA<N>_RELATORIO.md`, com seis seções: Concluído; Evidência (comando + saída real); Não concluído; Bloqueios; Decisões; Próximo passo proposto.
- `README`, `CHECKLIST` e `PENDING_INPUTS` atualizados na mesma etapa. Documentação só afirma o que o código faz.
- Sem push direto na `master` e sem merge sem aprovação de Isma.
- Sem segredo no repositório. Sem chamada real de LLM em teste.
- Antes de declarar a etapa concluída, rodar a suíte completa e `python3 scripts/check_readme.py`.

### Checkpoints

Trabalho em passos pequenos e visíveis. Erro descoberto no checkpoint custa minutos; erro descoberto no fechamento custa a etapa.

- **PR draft aberto no início da etapa**, assim que a branch nasce — não no fim. Cada push roda o CI e o vermelho aparece cedo, para todo mundo, sem depender de relato.
- **Um commit por bloqueante ou subtarefa, com push imediato.** Não acumular correções num commit só: é assim que uma correção apaga outra sem ninguém ver.
- **Comentário de checkpoint na issue ao fim de cada bloqueante:** o que foi feito, comando rodado e saída real. Poucas linhas bastam; número sem comando não vale.
- **Parada obrigatória se a suíte regredir** em relação ao checkpoint anterior: parar e reportar na issue, sem seguir corrigindo por cima do estrago.
- **Checkpoint é visibilidade, não aprovação.** O fechamento exige suíte completa verde, relatório e CI verde; validação externa somente leitura entra quando necessário.

### Comandos

- Suíte: `python -m pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=80` (o mesmo comando do CI; o binário `pytest` direto não coloca a raiz no `sys.path` e a coleta quebra).
- Métricas de retrieval: comando único definido na issue da etapa de avaliação, quando existir; a saída é JSON reproduzível.
