# Issue #23 — Frontend viewer/admin: relatório

## Concluído

- `GET /` serve frontend mínimo (`app/api/frontend.py`, registrado em
  `app/main.py`): pergunta única, tokens viewer e admin digitados pelo
  usuário em campos password e painéis lado a lado.
- Nenhum token embutido na página servida; identidade continua vindo
  só de `APP_TOKENS` na API, e token inválido é negado com 401.
- Fluxo sobre a API real, sem mock: a página chama `POST /query` com o
  token de cada papel e `GET /audit/{request_id}` (issue #22) com
  `X-User-Token` a partir da resposta, exibindo resposta, citações
  (fonte e página) e o registro de auditoria por painel.
- 401 aparece como token inválido e recusa da API/auditoria aparece
  como recusa, não como erro genérico. Saída escapada no cliente e
  nenhum asset externo.
- README com endpoint e instruções reais de uso local; CHECKLIST
  atualizado (inclui o merge da #22 em `2066a2b`).

## Evidência

Contrato prévio `tests/test_issue23.py` (commit `2a2ed3b`, branch
`issue-23-frontend`, PR draft #26), revalidado sobre a master
`2066a2b` pós-merge da #22:

```
$ python -m pytest tests/test_issue23.py -q
5 failed, 5 passed
```

Vermelhos pelo motivo certo (sem frontend servido, sem relatório,
README sem frontend); guardas verdes: diferença real viewer/admin
com chunk admin (viewer sem `documento_admin_teste.pdf`, admin com),
igualdade de fonte em pergunta pública, 401 em token inválido,
auditoria acessível a partir da resposta com fronteira 403. CI do
contrato: failure esperado (run 52188206269).

Após a implementação (commit `6b37d68`):

```
$ python -m pytest tests/test_issue23.py -q
2 failed, 8 passed   # restavam só relatório e README
```

Suíte completa local antes do fechamento documental: 146 passed,
2 failed (os dois de documentação desta issue), 1 skipped, cobertura
91%. `scripts/check_readme.py`: OK. Números finais da suíte e do CI
registrados no checkpoint de fechamento da issue #23.

## Não concluído

- Deploy público, cadastro de usuários e qualquer persistência de
  token no cliente: fora de escopo da issue.
- Laboratório de injection (issue #24) e conexão LLM/gateway
  (issue #12): fila seguinte, uma por vez.

## Bloqueios

Nenhum. Merge aguarda ok de Isma, como manda o protocolo.

## Decisões

- Frontend servido pela própria API em `GET /`, HTML/JS inline sem
  framework nem asset externo: demonstração local mínima, sem nova
  dependência nem superfície de build.
- Tokens digitados a cada uso e nunca embutidos nem persistidos no
  cliente: a página pública não carrega privilégio; quem decide o
  papel é a API via `APP_TOKENS`.
- Auditoria exibida é o registro real da issue #22, com a mesma
  fronteira de papel; o frontend não cria caminho novo de leitura.

## Próximo passo proposto

Merge do PR #26 com ok de Isma (validação externa somente leitura
opcional antes); fila seguinte: issue #24 (laboratório de injection),
depois #12 (conexão LLM pelo gateway, depende de decisão de provedor).
