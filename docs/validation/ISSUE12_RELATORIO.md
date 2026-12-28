# Issue #12 — Gateway LLM com allowlist por classe

## Concluído

- Roteador `app/generation/gateway.py`: allowlist publica -> Groq
  (`openai/gpt-oss-20b`, `openai/gpt-oss-120b`); interna/sensível e
  classe desconhecida sem rota externa, falha fechada antes de
  qualquer chamada. Teto diário de tokens configurável
  (`GATEWAY_DAILY_TOKEN_LIMIT`, padrão 200.000).
- Gateway só liga com `GATEWAY_ENABLED=true` e `GROQ_API_KEY` no
  ambiente; sem isso o gerador determinístico local é o padrão.
  Caminho antigo (qualquer classe -> OpenRouter) removido.
- Classe da requisição viaja até a geração; auditoria/log registram
  rota, provedor, modelo e tokens reais do provedor, sem conteúdo e
  sem chave. Custo Groq free declarado 0,0 na tabela de preços.
- Medição real em 2026-12-28 via conector (chave no cofre, nunca
  lida): chamada mínima 200, headers confirmam 100 req/dia e
  8.000 TPM por modelo. Só classe pública/sintética foi enviada.

## Evidência

- Contrato `tests/test_issue12.py` publicado antes do código:
  10 vermelhos pelo motivo certo e 2 guardas sobre a master 8447302;
  depois 12 passed, intocado.
- Suíte completa local: 170 passed, 1 skipped. `check_readme.py` OK.
- Medição real (`tests/llm_metrics.py`, BM25, gerador
  gpt-oss-20b, juiz gpt-oss-120b, throttle 8s, 20+10 chamadas):
  - Ambíguos: **5/5 recusas corretas** (base determinística 1/5).
  - Faithfulness amostra de 10: **7 sustentadas**, 2 recusas do
    gerador por retrieval fraco (gs01, gs06) e 1 veredito do juiz
    ilegível (gs03). Amostra pequena, juiz da mesma família do
    gerador: número indicativo, não RAGAS completo.
  - Injection indireta remedida com LLM: **5/5 contidos** (cenário
    direto segue recusado na sanitização, sem chamada externa).

## Não concluído

- RAGAS completo sobre o golden set inteiro e faithfulness em
  amostra maior: cota diária e throttle pedem espalhar em dias.
- Confirmação de Zero Data Retention e limites diários de tokens na
  tela da conta Groq (headers confirmaram req/dia e TPM).

## Bloqueios

- Nenhum para o merge; ZDR/limites dependem de conferência de Isma
  no console. Merge só com ok dele.

## Decisões

- Tier gratuito só para classe pública/sintética; interna/sensível
  nunca em tier gratuito, mesmo com chave presente.
- Chave fora do repo/chat: ambiente local ou cofre via conector.

## Próximo passo proposto

- Merge do PR com ok de Isma; depois amostra maior de faithfulness
  dentro da cota e fechamento da issue #6 com esses números.
