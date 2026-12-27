# Relatório — Etapa 9R (reranker: prova de ganho ou remoção)

Data: 2026-12-27. Issue #16, PR #17, branch `etapa-9r`.
Contrato: `tests/test_etapa9.py` (intocável), 5 vermelhos pelo motivo
certo na abertura, 2 guardas verdes.

## Concluído

- Medição reproduzível com e sem reranker em
  `tests/reranker_metrics.py::run_reranker_metrics`, ambiente
  declarado e fixado, split treino/teste sem vazamento e latência
  registrada (commit `c2396fb`, checkpoint 1/3 na issue #16).
- Decisão com os dois números: **remover o reranker** (commit
  `37954ed`, checkpoint 2/3). Saíram `app/retrieval/reranker.py`,
  `scikit-learn` do `requirements.txt` (órfão: só o reranker usava),
  o teste do reranker em `tests/test_retrieval.py` e
  `tests/test_reranker_decision.py`, que nem instanciava o reranker e
  foi substituído pelo contrato desta etapa.
- README, CHECKLIST, PENDING_INPUTS e definição de pronto atualizados
  só onde o estado mudou: nenhuma alegação de reranker ativo resta.

## Evidência

Ambiente da medição: retrieval BM25 (`dense_enabled=False`), sem
geração, unidade chunk, k=4, candidatos ao rerank = 20. Split
treino/teste estratificado por dificuldade, alternando por id:
20 itens de treino, 20 de teste, interseção vazia. O modelo
(`RerankerMLP`, hiperparâmetros originais) treinou só no treino;
features fixadas antes da medição, sem tuning sobre o teste.

Comando: `PYTHONPATH=. python -m tests.reranker_metrics`

Saída real no conjunto de teste (20 itens):

| Cenário | recall@4 | precision@4 | latência média |
|---|---|---|---|
| sem reranker | 0,60 (12 hits) | 0,15 | 0,26 ms |
| com reranker | 0,65 (13 hits) | 0,1625 | 4,11 ms |

Validação cruzada exploratória em 5 folds (fora do contrato):
sem reranker 23/40 hits, com reranker 26/40; 4 folds positivos e
1 negativo.

Pós-remoção, o mesmo comando reproduz o cenário sem reranker
(recall@4 0,60, precision@4 0,15, latência 0,26 ms) e retorna
`com_reranker: null` — o cenário com reranker foi medido antes da
remoção e fica registrado neste relatório e no checkpoint 1/3.

Guardas intactas: recall base do golden set 0,575 e precision
0,14375 no ambiente declarado da 6R; ACL com 0 vazamentos e admin
recuperando 5/5.

## Não concluído

- Ganho de retrieval em si: recall@4 segue 0,575 na linha de base.
  Medir o reranker não resolveu a qualidade de busca; melhoria de
  retrieval continua trabalho posterior com meta numérica e corpus
  maior.
- Reranker operável de verdade exigiria fonte de rótulos de treino
  fora do golden set (cliques, julgamentos humanos, corpus rotulado).
  Sem isso, não há o que ligar no caminho real honestamente.

## Bloqueios

Nenhum bloqueio técnico. O bloqueio é de desenho e foi o motivo da
decisão: não existe fonte de rótulos de treino fora do instrumento
de avaliação.

## Decisões

- **Remover, apesar do ganho de laboratório.** +1 item em 20 no
  teste (+3/40 na validação cruzada, com 1 fold negativo) em corpus
  mínimo, com latência ~16x maior, não é ganho consistente que
  justifique o componente. Decisivo: ligar o MLP no caminho real
  exigiria treinar no próprio golden set, contaminando as métricas
  futuras — o instrumento de medição viraria dado de treino, contra
  a tese de governança do projeto.
- `scikit-learn` saiu junto: era dependência órfã, só o reranker
  importava. Menos superfície, clone limpo mais leve.
- A medição fica no repo (`tests/reranker_metrics.py`) para a
  decisão ser auditável e reexecutável no cenário sem reranker.

## Próximo passo proposto

Merge do PR #17 na master com ok de Isma e CI verde; validação
externa somente leitura opcional. Fila seguinte: Etapa 10R
(instalação limpa e CI) e depois 1R (verdade documental completa).
