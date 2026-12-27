# Relatório — Issue #22: Painel de auditoria por resposta

Melhoria 1 de 4 da fila pós-estabilização (mais simples primeiro, decisão
de Isma em 2026-12-27). Branch `issue-22-auditoria`, PR draft #25.
Contrato `tests/test_issue22.py` publicado antes do código, intocável.

## Concluído

- `GET /audit/{request_id}` retorna os valores reais da requisição:
  chunks usados (`chunk_id`, fonte, página, classe), papel, classe de
  dado, rota/provedor/modelo, tokens, custo, latência e decisão.
- Decisão explícita em todos os caminhos do `/query`:
  `resposta_com_citacao`, `resposta_sem_citacao`, `recusa_grounding`,
  `recusa_orcamento`, `recusa_injection`, `token_invalido` e `cache`.
- Fronteira de papel: token no header `X-User-Token`; 401 sem token
  válido, 404 para `request_id` inexistente, 403 quando o papel do
  solicitante difere do papel da requisição (admin lê qualquer uma).
  Viewer não vê chunk admin nem metadado que o revele.
- Sem conteúdo de chunk e sem pergunta crua no registro — só
  metadados auditáveis.
- Cache devolve `request_id` próprio (antes devolvia o da geração
  original) e gera auditoria com decisão `cache` e custo zero.
- 429 de orçamento traz `request_id` no corpo para permitir auditar a
  recusa.
- Correção exposta pela suíte completa: usuário novo no orçamento
  herdava o custo total global e nascia bloqueado com teto baixo;
  agora começa em zero (fallback legado só para `default_user`).
- README e CHECKLIST descrevem o painel sem alegar além do
  implementado.

## Evidência

Contrato revalidado sobre a master `6185717` antes do código:

```
python -m pytest tests/test_issue22.py -q
7 failed, 1 passed
```

Vermelhos pelo motivo certo (`/audit` ausente, cache com request_id
original, 429 sem request_id, relatório ausente); guarda verde.

Após a implementação (checkpoint 1, commit `bc903f5`):

```
python -m pytest tests/test_issue22.py -q
1 failed, 7 passed
```

Único vermelho: relatório/README. A suíte completa expôs duas
regressões de integração — chunks de teste sem `chunk_id` quebrando a
auditoria e o orçamento herdado descrito acima — corrigidas sem tocar
no contrato. Suíte completa final e CI do PR #25 registrados no
checkpoint de fechamento da issue #22.

## Não concluído

- Persistência externa, retenção e exportação de auditoria: fora de
  escopo da issue. O registro é em memória (teto de 1000 registros,
  mais antigos descartados) e some no reinício do processo.
- Frontend do painel: melhoria 2 da fila (issue #23).
- Auditoria de cache não lista chunks: o cache não guarda os chunks da
  geração original, e o registro declara isso com lista vazia e classe
  mais restritiva, sem inventar dado.

## Bloqueios

Nenhum. Sem chamada real de LLM em teste; geração determinística.

## Decisões

- Endpoint separado em vez de embutir a auditoria na resposta do
  `/query`: quem pergunta não precisa receber metadado de governança, e
  a fronteira de papel fica num lugar só.
- Leitura restrita ao papel da requisição ou admin: mais simples e
  mais seguro que filtrar campos por papel dentro do registro.
- Registro em memória com teto: proporcional ao protótipo educacional;
  persistência é decisão futura com retenção definida.

## Próximo passo

Merge do PR #25 com ok de Isma. Fila seguinte: issue #23 (frontend
viewer/admin), depois #24 (laboratório de injection) e #12 (conexão
LLM pelo gateway).
