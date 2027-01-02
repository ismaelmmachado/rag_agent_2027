# Relatório — Etapa 32.0: consertar a régua (issue #32)

## Concluído
- Contrato prévio `tests/test_issue32_0.py` publicado antes do código
  (3 vermelhos pelo motivo certo, 1 guarda verde de hash das
  perguntas/respostas), intocado durante a execução.
- Validador de âncoras `validate_anchors` em `tests/validate_golden_set.py`:
  âncora válida é fonte|página|trecho literal em exatamente um chunk;
  impossível (0) ou ambígua (>1) reprova. Roda na suíte/CI pelo contrato.
- Casamento da métrica corrigido em `tests/retrieval_metrics.py`
  (`chunk_matches_ref`) e `tests/reranker_metrics.py`: hit exige fonte,
  página e trecho; substring solta não conta mais.
- 14 âncoras corrigidas item a item (abaixo), só onde a ref não casava
  com exatamente um chunk da fonte/página declarada. Nenhuma pergunta ou
  resposta esperada foi editada (hash no contrato). Busca não mudou:
  nenhum arquivo de `app/` foi tocado.
- Guardas antigas que fixavam recall 0,575 (etapas 9R, #24, #43) e os
  números documentais (etapa 1R) atualizados para a nova linha de base,
  decisão registrada aqui: a guarda protegia a régua velha, que é o
  defeito desta etapa.

### Correções item a item
| Item | Antes | Depois | Motivo |
|---|---|---|---|
| gs07 | `§ 2 do Art. 10` | `§ 2º – O mandato dos membros da Diretoria` | trecho inexistente em qualquer chunk |
| gs08 | `Par. único do Art. 36` | `Parágrafo único: A extinção da pessoa jurídica` | idem |
| gs19 | `Par. único` (2ª ref) | `Parágrafo Único – As decisões da Assembleia Geral` | idem; forma curta também ambígua na página |
| gs26 | `composição` p.4 | `cada Sínodo, além do Secretário Geral` p.4 | palavra só existia em chunk de outra página |
| gs28 | `Par. único` p.4 | `Paragrafo único: Quando o Secretário Geral` p.4 | trecho inexistente; grafia real do chunk |
| gs29 | `§ 1 do Art. 27` | `§ 1º - As contas bancárias serão abertas` | trecho inexistente |
| gs32 | `Par. único` p.3 | `Parágrafo Único – Para a dissolução` | idem |
| gs39 | `§ 1 Art. 15`, `§ 2 Art. 15` | `§ 1º- Nas reuniões extraordinárias`, `§ 2º- As reuniões extraordinárias` | idem |
| gs40 | `§ 2 Art. 27` | `§ 2º - A abertura de contas bancárias` | idem |
| gs51 | `registro` | `REGISTRO INTERNO DO CONSELHO` | substring casava com chunks do Estatuto |
| gs52 | `financas.pdf\|5\|reserva` | `financas.pdf\|1\|fundo reserva` | página errada |
| gs53 | `processos.pdf\|2\|disciplinar` | `processos.pdf\|1\|Processo disciplinar interno` | página errada |
| gs54 | `salarios` | `salários pagos` | trecho inexistente (acento) |
| gs55 | `atas_sigilosas.pdf\|7\|litígio` | `atas_sigilosas.pdf\|1\|Ata sigilosa da última reunião` | página errada |

## Evidência
- Antes (master `ac880cb`): `python -m tests.retrieval_metrics` →
  recall@4 0,575, precision@4 0,14375, 17 sem hit, ACL 0/5-5,
  recusas fora 5/5, ambíguos 1/5.
- Depois (mesmo comando, mesma busca BM25 declarada): recall@4 **0,70**
  (28/40), precision@4 **0,175**, 12 sem hit
  (gs01, gs03, gs06, gs11, gs13, gs17, gs21, gs25, gs26, gs34, gs38, gs39),
  ACL 0 vazamentos/admin 5/5, recusas fora 5/5, ambíguos 1/5.
- Leitura honesta: +6 itens eram âncora impossível com chunk certo já
  recuperado (gs07, gs08, gs28, gs29, gs32, gs40); −1 item era falso
  acerto da régua velha (gs01: `Art. 1` casava por substring com
  Art. 17/18/19 fora da página declarada). Saldo +5. **Não é melhoria
  de busca** — é a régua parando de mentir nos dois sentidos.
- Contrato: `pytest tests/test_issue32_0.py -q` → 4 passed.
- Suíte completa e CI: ver checkpoint de fechamento na issue #32.

## Não concluído
- Etapas 32.1–32.4 não começaram. Parada para aprovação de Isma da nova
  linha de base (0,70) e do merge do PR #45.
- gs28: a âncora aponta o parágrafo único pretendido, mas esse chunk
  trata de voz/voto, não de substituição — a resposta esperada segue
  sem suporte literal no corpus. Registrado, não maquiado; corrigir
  pergunta/resposta é decisão fora desta etapa.

## Bloqueios
- Nenhum técnico. Merge e 32.1 dependem de aprovação de Isma.

## Decisões
- Âncora definida pelo texto que responde, sem olhar ranking.
- Guardas de linha de base antiga atualizadas para 0,70 nesta etapa.
- Nova linha de base oficial proposta: recall@4 0,70, precision@4 0,175,
  BM25 declarado, k=4, unidade chunk. Meta da 32.1 passa a ser ≥0,80.

## Próximo passo proposto
- Isma aprova (ou não) a nova linha de base e o merge. Aprovado, etapa
  32.1: tokenização normalizada com meta ≥0,80 e holdout.
