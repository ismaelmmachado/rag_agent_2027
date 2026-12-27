# Etapa 1R — Verdade documental completa: relatório

## Concluído

- `README.md` reescrito para o estado pós-Etapa 10R: pipeline real no
  `/query`, identidade padrão negar, cache exato usado pela API, golden set
  real de 55 itens, números da rodada registrada, limites honestos e limite
  semântico do `scripts/check_readme.py` declarado.
- `CHECKLIST.md` reconciliado: ordem executada do plano, rodada registrada
  pós-10R, pendências restantes sem maquiagem; fora contagens antigas,
  `run_evals.py` dado como existente e Etapa 10 pendente duplicada.
- `PENDING_INPUTS.md` reconciliado com os quatro inputs humanos completos:
  modelo LLM com créditos, corpus maior, rodada real em produção e decisão
  do gateway (issue #12).
- `docs/DEFINICAO_DE_PRONTO.md` fechada: critério documental marcado com
  evidência desta etapa; todos os critérios da lista estão marcados.
- `AGENTS.md` atualizado para a condução atual: Zeus conduz com
  testes-contrato prévios e checkpoints, outro agente valida pontos
  específicos somente leitura quando necessário, Isma aprova etapa e merge.
- Contrato `tests/test_etapa1.py` publicado antes da correção, intocado
  durante a execução.

## Evidência

Auditoria sobre a master pós-merge da 10R (`ff4e04d`, CI da master verde,
run 52101232145). Divergências encontradas e cobradas pelo contrato:
README descrevendo stub/token qualquer/golden set placeholder, CHECKLIST e
PENDING_INPUTS com contagens antigas e itens mortos, critério documental
aberto na definição de pronto e papéis desatualizados no `AGENTS.md`.

```text
$ python -m pytest tests/test_etapa1.py -q   # sobre a master, antes da correção
8 failed, 2 passed

$ python -m pytest tests/ -q --ignore=tests/test_etapa1.py
120 passed, 1 skipped

$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

Números documentados, todos de rodadas registradas: suíte pós-10R com
120 passed, 1 skipped e cobertura 88,95%; retrieval por chunk com
recall@4 0,575 e precision@4 0,14375; ACL gs51–gs55 com 0 vazamentos e
admin 5/5; recusas fora de escopo 5/5 e ambíguos 1/5.

Suíte completa e CI do commit final registrados no checkpoint de fechamento
da issue #20.

## Não concluído

- Nenhum item do critério de aceite da 1R ficou aberto.
- Fora do escopo, declarado: faithfulness/RAGAS real, corpus maior, rodada
  em produção e gateway LLM seguem pendentes de input/decisão humana.

## Bloqueios

- Nenhum bloqueio técnico. Os bloqueios restantes do projeto são os inputs
  humanos listados em `PENDING_INPUTS.md`.

## Decisões

- Documentar a rodada registrada pós-10R (120 passed) em vez de prometer
  contagem futura: número em documento precisa de rodada que o produziu.
- Declarar o limite do `check_readme.py` no README em vez de fingir
  verificação semântica: ele confere endpoints, arquivos, testes e módulos
  mencionados, não a verdade das afirmações.
- Manter a descrição honesta de protótipo educacional mesmo com todos os
  critérios da definição de pronto marcados: qualidade de busca baixa e
  ausência de LLM real medido impedem declarar sistema validado para uso.

## Próximo passo proposto

Merge do PR da 1R com ok de Isma, encerrando a fila de estabilização
(3 → 7R → 4R → 5R → 6R → 8R → 9R → 10R → 1R). Depois, por decisão dele:
conexão LLM pela política de gateway da issue #12 e melhorias futuras
registradas — frontend com troca de papel, painel de auditoria e
laboratório de injection — uma por vez, com contrato prévio.
