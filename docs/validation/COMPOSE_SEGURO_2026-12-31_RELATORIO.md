# Compose seguro por padrão — issue #38 (2026-12-31)

Etapa 3 do plano de correção segura da autoanálise de 2026-12-31.
Base: `master` em `76aac31`. Branch: `etapa-3-compose-seguro`, PR #39.
Contrato publicado antes do código em `a4a9fff`
(`tests/test_compose_seguro.py`, 9 testes), falhando na base com
6 failed, 3 passed pelos motivos certos.

## Concluído

- **`docker-compose.yml` fechado por padrão**: único mapeamento de
  porta `127.0.0.1:8000:8000`, com comentário no arquivo. Clone limpo
  seguindo só o Compose não expõe mais o serviço na rede. Commit
  `42fc541`.
- **Chaves mortas removidas**: `OPENROUTER_API_KEY` e `OPENAI_API_KEY`
  fora do Compose — nenhum código as lê desde a issue #12.
  `.env.example`, `MANUAL.md` e `README.md` conferidos na base: já
  estavam limpos delas, e o contrato agora fixa a ausência nos quatro
  arquivos. Commit `42fc541`.
- **Variáveis reais mantidas**: `APP_TOKENS`, `LLM_MODEL` e gateway
  Groq (`GATEWAY_ENABLED`, `GROQ_API_KEY`, `GATEWAY_MODEL`,
  `GATEWAY_DAILY_TOKEN_LIMIT`) no Compose e no `.env.example`,
  fixadas pelo contrato.
- **Exposição pública só explícita**: `docker-compose.public.example.yml`
  novo, não carregado automaticamente (não é
  `docker-compose.override.yml`), com `ports: !override` para
  `0.0.0.0:8000:8000` — substitui a lista de portas em vez de somar um
  segundo mapeamento — e avisos de token forte e firewall. MANUAL
  ganhou subseção Docker com o padrão fechado, o comando do override
  e o aviso de não renomear o exemplo para o nome automático.
  Commits `42fc541` e `ed420b8`.
- **Raiz no estado real**: README declara o bind loopback, CHECKLIST
  registra a issue #38, PENDING_INPUTS registra o padrão fechado;
  contagem única de suíte 204 passed, 1 skipped nos quatro documentos.
  Commit `ed420b8`.
- **Contratos anteriores atualizados, declarados na issue**:
  `test_etapa10.py` troca as chaves mortas pelas variáveis reais;
  `test_limpeza_documental.py` troca o hash pin do Compose da base
  pelo contrato desta etapa (bind + ausência, mais forte que igualdade
  de bytes); `test_etapa1.py` atualiza a contagem mantendo a asserção.
  Nenhum assert enfraquecido. Commit `ed420b8`.

## Evidência

- Contrato na base `76aac31`:
  `python -m pytest tests/test_compose_seguro.py -q` → **6 failed,
  3 passed** (bind, todas as interfaces, chaves mortas no Compose,
  override ausente, MANUAL e README sem a instrução; passam docs já
  limpos e variáveis reais presentes).
- Após o Compose (`42fc541`): contrato **7 passed, 2 failed**, os 2
  restantes sendo MANUAL/README do checkpoint seguinte.
- Parse do Compose (Docker ausente no ambiente de Zeus, limite
  declarado): YAML do arquivo principal → `ports:
  ['127.0.0.1:8000:8000']`, environment só com as 6 variáveis reais;
  override de exemplo → `ports: ['0.0.0.0:8000:8000']`.
- Clone limpo da branch: mesmo parse, sem
  `docker-compose.override.yml` — sobe fechado pelo arquivo, sem
  override automático. Não foi executado `docker compose up` real:
  não há Docker neste ambiente; a prova é o parse equivalente a
  `docker compose config` nos campos que decidem exposição e ambiente.
- Contratos focados: `pytest tests/test_compose_seguro.py
  tests/test_etapa10.py tests/test_limpeza_documental.py
  tests/test_etapa1.py -q` → **50 passed**.
- `python3 scripts/check_readme.py` → `README OK: documentacao
  reflete o codigo.`
- Suíte completa local (venv do projeto, `NO_PROXY` local, sem chamada
  externa): `python -m pytest tests/ -q --cov=app` → **204 passed,
  1 skipped** em 136s, cobertura **92%** (692 statements, 57
  descobertos). Aritmética: 196 da base + 9 do contrato − 1 do hash
  pin substituído = 204.
- CI do PR #39: vermelho esperado nos commits do contrato e do
  Compose (contrato ainda aberto); verde exigido no commit final
  antes do merge, conferido na issue #38.

## Não concluído

- `docker compose up` real não executado (sem Docker no ambiente);
  quem tiver Docker pode confirmar com `docker compose config` e
  `curl localhost:8000/health` seguindo o MANUAL.
- Dockerfile segue sem usuário não-root e sem healthcheck, e a imagem
  segue com dependências de teste — fora desta etapa, registrado na
  autoanálise.
- VPS/tokens do piloto, branch protection e issues #32–#35 intocados,
  por decisão registrada.

## Bloqueios

- Nenhum nesta etapa.

## Decisões

- Bind no arquivo principal, não em override local fora do repo: o
  padrão seguro tem que ser o que o clone limpo recebe; o piloto na
  VPS já escutava só local por override não versionado, e agora o
  repo declara o mesmo padrão.
- Override público como arquivo de exemplo com sufixo `.example`, não
  instrução solta: o arquivo é revisável e testado pelo contrato, e o
  sufixo impede o carregamento automático do Compose.
- `!override` em vez de somar mapeamento: sem ele, o override
  publicaria loopback e rede ao mesmo tempo; substituir deixa a
  exposição exatamente como declarada. Exige Compose v2.24+,
  declarado no exemplo e no MANUAL.
- Remover as chaves mortas em vez de mantê-las "por compatibilidade":
  variável que nenhum código lê só convida a colocar segredo inútil
  no `.env`.

## Próximo passo proposto

- Etapa seguinte do plano: #35 (primeira execução sem travar) ou
  cobertura do gateway, na ordem da autoanálise. Merge deste PR
  preservando commits, branch apagada e issue #38 encerrada no
  fechamento, conforme autorização de Isma de 2026-12-31.
