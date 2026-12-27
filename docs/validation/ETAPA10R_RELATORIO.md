# Etapa 10R — Clone limpo / CI / ambiente

## Concluído

- `.env.example` com todas as variáveis que o código lê: `APP_TOKENS`
  (formato `token:papel,...`; sem ele, `/query` nega tudo com 401),
  `LLM_MODEL`, `OPENROUTER_API_KEY` e `OPENAI_API_KEY` (opcionais; sem
  chave, geração determinística local).
- `docker-compose.yml` com `env_file: .env` e injeção explícita das
  quatro variáveis.
- Código morto removido: `app/llm_config.py` (ninguém importava) e o
  pacote `openrouter` do `requirements.txt` (só o código morto usava).
- README executável: venv, `cp .env.example .env`, ajuste de
  `APP_TOKENS` antes do primeiro `/query`, carregamento das variáveis,
  `python -m pytest` (o binário direto quebra a coleta), servidor,
  primeira pergunta autenticada e caminho Docker.
- Isolamento da suíte (`tests/conftest.py`): tokens de teste e ausência
  de chave de LLM fixados por fixture, para seguir o README não quebrar
  os testes nem a medição depender do ambiente de quem roda.

## Evidência

Contrato `tests/test_etapa10.py` publicado antes do código, revalidado
sobre a master `8fe6fd2`: 8 failed pelo motivo certo, 2 guardas verdes;
suíte completa 112 passed, 8 failed, 1 skipped.

Clone limpo em diretório descartável, venv novo, instalação somente de
`requirements.txt`, `cp .env.example .env` e variáveis carregadas como
manda o README:

- Primeira rodada expôs defeito real: com o `.env` de exemplo carregado,
  5 testes falhavam com 401 (dependiam do ambiente). Corrigido pelo
  isolamento da suíte acima.
- Suíte completa no clone: **119 passed, 1 failed, 1 skipped, cobertura
  89,12%** — o único vermelho era este relatório ainda ausente.
- API no clone: `GET /health` 200; `POST /query` com o token de exemplo
  do `.env.example` 200 com citação do Estatuto; token inválido 401.
- `python3 scripts/check_readme.py` OK no clone.

Checkpoints por bloqueante na issue #18, com hash, comando e saída real.
CI do PR #19 observado no commit final.

## Não concluído

- Verdade documental completa do README/CHECKLIST/PENDING_INPUTS segue
  sendo a Etapa 1R; aqui só a instalação executável.
- Gateway/allowlist com falha fechada seguem fora de escopo (issue #12).

## Bloqueios

Nenhum. Registro de ambiente: `/tmp` deste ambiente é tmpfs pequeno e a
primeira tentativa de venv lá falhou por espaço; a prova foi refeita em
diretório descartável no workspace e removida ao fim.

## Decisões

- Remover `llm_config.py`/`openrouter` em vez de ligá-los: a geração já
  lê `LLM_MODEL` e chaves direto; componente fora do caminho real não
  conta como entregue.
- Suíte determinística por fixture, não por instrução no README: quem
  segue a instalação não deve precisar desfazer o ambiente para testar.

## Próximo passo

Merge do PR #19 na master com ok de Isma; fila seguinte: Etapa 1R
(verdade documental). Ao concluir a estabilização, lembrar as
melhorias futuras registradas (frontend com troca de papel, painel de
auditoria, laboratório de injection).
