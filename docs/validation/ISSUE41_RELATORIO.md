# Cobertura do gateway ≥90% — issue #41 (2026-12-31)

Base: `master` em `38ca3c6`. Branch: `issue-41-cobertura-gateway`,
PR #42. Etapa 5 da autoanálise de 2026-12-31. Contrato publicado
antes de qualquer outro arquivo da etapa em `bc59f40`
(`tests/test_issue41_gateway_cobertura.py`, 42 testes) e não alterado
depois de publicado. Autorização de Isma: executar a etapa e mergear
após CI verde.

## Concluído

- **Gateway de 71% para 100%** (`bc59f40`): 42 testes de
  comportamento dos caminhos de decisão que estavam descobertos na
  base (linhas 59-60, 71-85, 111-112, 114 de
  `app/generation/gateway.py`), sem nenhuma mudança em `app/` — o
  comportamento já existia, faltava prova de que ele não quebrou.
- **Cliente real Groq com `requests.post` mock** (nenhuma rede):
  sucesso com payload exato (modelo, mensagens, `max_tokens=400`,
  timeout 60, header de autorização), conteúdo com espaços aparado,
  tokens de `usage` lidos; status 401/429/500 retornando `None`;
  conteúdo vazio/`None`/ausente retornando `None`; sem `usage` ou
  com `usage` parcial, tokens zerados sem quebrar.
- **Erro, vazio e malformada viram fallback local**: exceção do
  provedor em `chamar_gateway` retorna `None` sem consumir o teto
  diário (a chamada boa seguinte ainda sai e o consumo dela fecha o
  teto); resultado `None`/`{}`/sem conteúdo é recusado; resposta sem
  `choices`, com `choices` vazia, JSON quebrado, erro de conexão,
  status de erro e conteúdo só com espaços caem para `None` pelo
  caminho real mockado; no `generate_answer`, provedor quebrado cai
  para o fallback determinístico com citação e sem vazar a chave.
- **Teto diário**: valor inválido no ambiente (`abc`, `10.5`, vazio)
  volta ao teto padrão declarado sem derrubar nem liberar geral;
  teto zero ou negativo bloqueia antes de qualquer chamada.
- **Allowlist e falha fechada**: modelo alternativo da allowlist
  (`openai/gpt-oss-120b`) roteia e registra metadados
  (provedor/rota/classe/modelo); modelo fora da allowlist via
  `GATEWAY_MODEL` nunca chama o cliente; classes interna, sensível,
  desconhecida e vazia falham fechadas direto no gateway; opt-in
  exige exatamente `true` (qualquer caixa) **e** chave presente —
  `1`/`yes`/vazio/chave vazia não ligam o gateway.
- **Auditoria da rota gateway sem conteúdo**: `/query` público com
  gateway mockado registra rota `gateway`, provedor `groq`, modelo,
  classe `publica` e tokens reais do provedor (111/22 no teste), sem
  conteúdo de chunk, sem pergunta crua e sem chave no registro.
- **Documentação no estado real**: README, MANUAL, CHECKLIST e
  PENDING_INPUTS com contagem única 258 passed, 1 skipped e
  cobertura 96% de `app/` (gateway em 100%); pin de contagem em
  `tests/test_etapa1.py` atualizado de 216 para 258 mantendo a
  asserção, mesmo padrão declarado da issue #35. Nenhum outro teste
  existente mudou; nenhum assert enfraquecido.

## Evidência

Ambiente local declarado: venv `~/workspace/rag-agent-zeus-venv`
(Python 3.12.3), `NO_PROXY` definido, nenhuma chamada real de rede
ou LLM em nenhum teste (cliente injetado e `requests.post` mock).

- Linha de base `38ca3c6` reproduzida antes de codar:
  `python -m pytest tests/ --cov=app --cov-report=term-missing
  --cov-fail-under=80 -q` → **216 passed, 1 skipped**, cobertura
  total **94,30%**, `app/generation/gateway.py` **71%** (52 stmts,
  15 miss: 59-60, 71-85, 111-112, 114). O gate da etapa falha na
  base por esse número (71% < 90%).
- Contrato no recorte: `python -m pytest
  tests/test_issue41_gateway_cobertura.py
  --cov=app.generation.gateway --cov-fail-under=90 -q` →
  **42 passed**, gateway **98%** só com o contrato (a linha 100,
  gateway não configurado, é coberta pela issue #12); contrato +
  issue #12 → 54 passed, gateway **100%**.
- Gate da etapa na suíte inteira: `python -m pytest tests/
  --cov=app.generation.gateway --cov-report=term-missing
  --cov-fail-under=90 -q` → **258 passed, 1 skipped**,
  `app/generation/gateway.py` 52 stmts, 0 miss, **100%**.
- Suíte completa no comando do CI: `python -m pytest tests/
  --cov=app --cov-report=term-missing --cov-fail-under=80 -q` →
  **258 passed, 1 skipped**, cobertura total **96,29%** (755 stmts,
  28 miss); `python3 scripts/check_readme.py` → `README OK`.
- CI do PR #42: verde exigido no commit final antes do merge,
  registrado no fechamento da issue #41.

## Não concluído

- Chamada real ao Groq não executada nesta etapa (fora de escopo; o
  caminho real é provado com `requests.post` mockado, incluindo
  payload, status de erro e resposta malformada).
- Cobertura dos demais módulos não foi alvo: restam 28 linhas
  descobertas fora do gateway (maior bloco: `hybrid.py`, 12), sem
  meta nova declarada nesta etapa.
- Issues #32–#34, VPS/tokens do piloto e branch protection
  intocados, por decisão registrada.

## Bloqueios

- Nenhum nesta etapa. Nenhum teste novo revelou defeito de
  comportamento em `app/`; nenhuma correção de produção foi
  necessária.

## Decisões

- Contrato como testes de comportamento, não como número solto: o
  gate executável é o comando de cobertura do gateway com
  `--cov-fail-under=90`, que falha na base (71%) e passa no
  fechamento (100%); cada teste fixa um caminho de decisão e fica
  vermelho se o comportamento quebrar — cobertura é consequência,
  não o objetivo isolado.
- Cliente real testado via mock de `requests.post`, não só cliente
  injetado: era o bloco descoberto inteiro (71-85) e é onde uma
  regressão de payload, status ou parsing passaria invisível.
- Resposta só com espaços fixada como fallback pelo caminho real
  (o cliente apara e o chamador recusa vazio), sem mudar o
  comportamento de cliente injetado que devolva espaços — nenhum
  comportamento foi alterado nesta etapa.
- Teto inválido no ambiente mantém o padrão declarado (200 mil
  tokens/dia) em vez de erro fatal ou liberação: configuração
  errada não pode derrubar a geração nem abrir a cota.

## Próximo passo proposto

- Merge do PR #42 preservando os commits, branch apagada e issue
  #41 encerrada no fechamento, conforme autorização de Isma de
  2026-12-31, após CI verde no commit final.
- Fila restante das melhorias, uma por vez e só com decisão de
  Isma: #32 (retrieval com meta numérica), #33 (corpus maior) e
  #34 (rodada real em produção observada).
