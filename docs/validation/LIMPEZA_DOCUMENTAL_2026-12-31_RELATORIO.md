# Limpeza documental com check estendido — issue #36 (2026-12-31)

Etapa 2 do plano de correção segura da autoanálise de 2026-12-31.
Base: `master` em `c4485f0`. Branch: `etapa-2-limpeza-docs`, PR #37.
Contrato publicado antes do código em `92b40ba`
(`tests/test_limpeza_documental.py`, 22 testes), falhando na base com
19 failed, 3 passed pelos motivos certos.

## Concluído

- **5 `.md` falsos arquivados** em `docs/archive/`, com banner de
  arquivado e índice (`docs/archive/README.md`): `IMPROVEMENTS.md`
  (piloto com stubs, 23/23 testes), `PHASE_0_ALIGNMENT.md`,
  `PREFLIGHT_REPORT.md` (FAIL de 2025-09-25), `DEPLOYMENT_CHURCH.md`
  (chave OpenAI, caminho removido na issue #12) e
  `ORCHESTRATION_PI_DEV.md` (modelo de outro agente). Referência em
  `docs/AGENT_SPEC.md` atualizada para o caminho arquivado.
  Commit `34c190f`.
- **`CASES.md` corrigido** na raiz: cenários marcados como hipotéticos
  sobre o pipeline real do `/query`, sem reranker e sem HITL no
  caminho. **`GLOSSARY.md` corrigido**: termos reais do domínio (ACL,
  classe de sensibilidade, golden set, recall@4, gateway, fallback,
  quarentena etc.). Commit `34c190f`.
- **Plano de correção em fonte única**: conteúdo mais novo (2026-12-26)
  em `docs/rag-agent-2027-plano-correcao.md` com banner de histórico —
  o caminho referenciado pelos comentários `Ref:` do código — e cópia
  divergente de `docs/validation/` apagada. Commit `81dde48`.
- **`reports/evals.json` placeholder apagado** (afirmava avaliação
  pendente com 1 chunk, contra as medições reais). Commit `81dde48`.
- **`scripts/check_readme.py` estendido** cobrindo todos os `.md` da
  raiz contra as afirmações falsas conhecidas: piloto com stubs,
  `OPENAI_API_KEY`/`OPENROUTER_API_KEY` como caminho, reranker
  presente, frases falsas conhecidas e contagens de suíte divergentes
  entre documentos da raiz. Relatórios históricos em
  `docs/validation/` e o arquivo em `docs/archive/` fora da varredura.
  Commit `c75c62f`.
- **Raiz no estado real**: contagem única de suíte (196 passed,
  1 skipped, cobertura 92%) em README, CHECKLIST, PENDING_INPUTS e
  MANUAL — antes 120/170/174 divergentes; faithfulness 23/26 e
  gateway medido no README; issues #12, #6 e #36 no CHECKLIST;
  pendência de ZDR encerrada no PENDING_INPUTS. Asserção de contagem
  em `tests/test_etapa1.py` atualizada de 120 para 196, declarada na
  issue, sem remover a asserção. Commit `c331024`.

## Evidência

- Contrato na base `c4485f0`:
  `pytest tests/test_limpeza_documental.py -q` → **19 failed, 3 passed**
  (os 3: check antigo verde no README, `docs/validation/` fora da
  varredura, `docker-compose.yml` intocado).
- Check estendido antes da correção da raiz: vermelho com as 3 causas
  reais (`branch aguardando merge`, reranker sem "removido" na linha,
  contagens 120/170/174 divergentes) — registrado no checkpoint 3 da
  issue #36.
- `python3 scripts/check_readme.py` → `README OK: documentacao reflete
  o codigo.`
- Contrato e etapa 1R: `pytest tests/test_limpeza_documental.py
  tests/test_etapa1.py -q` → **32 passed**. O contrato injeta cada
  afirmação falsa conhecida num `.md` da raiz em cópia isolada e exige
  check vermelho; injeta as mesmas em `docs/validation/` e exige
  verde.
- Suíte completa local (ambiente declarado: venv do projeto,
  `ANONYMIZED_TELEMETRY=False`, sem chamada externa):
  `python -m pytest tests/ -q` → **196 passed, 1 skipped** em 111s.
  Cobertura medida na rodada com `--cov=app`: **92%** (692 statements,
  57 descobertos), acima do piso de 80% do CI.
- CI do PR #37 verde no commit `c331024` (run 53051144200, success);
  CI do commit deste relatório conferido antes do merge.
- `docker-compose.yml` byte a byte igual ao da base (hash fixado no
  contrato): variáveis mortas e bind são a etapa seguinte.

## Não concluído

- `docker-compose.yml` segue injetando variáveis de provedores
  removidos e publicando `8000:8000` em todas as interfaces — etapa
  seguinte do plano, fora desta por decisão registrada.
- Documentos de especificação em `docs/` (PRODUCT, ARCHITECTURE etc.)
  não foram auditados nesta etapa; a varredura nova cobre a raiz.
- A contagem de suíte declarada na raiz é conferida quanto a
  consistência entre documentos, não contra a rodada atual: atualizar
  a contagem continua sendo dever de quem muda a suíte, agora com
  divergência detectável.

## Bloqueios

- Nenhum nesta etapa. Tokens do piloto na VPS e branch protection
  seguem pendentes fora dela, sem toque aqui.

## Decisões

- Arquivar em `docs/archive/` em vez de apagar: registro histórico
  preservado fora da raiz e fora da varredura, com banner e índice;
  apagar esconderia o histórico que explica decisões antigas.
- `DEPLOYMENT_CHURCH.md` arquivado em vez de reescrito: o guia vigente
  de instalação é o `MANUAL.md`, provado em cópia limpa; manter dois
  guias recriaria a divergência que esta etapa remove.
- Fonte única do plano em `docs/` (não em `docs/validation/`): é o
  caminho que os comentários `Ref:` do código referenciam; o conteúdo
  que ficou é o mais novo, com banner de histórico.
- Contagem de suíte na raiz como valor único consistente, em vez de
  contagens datadas por etapa: documento da raiz declara o estado
  vigente; histórico de contagens vive nos relatórios.

## Próximo passo proposto

- Etapa seguinte do plano: `docker-compose.yml` seguro por padrão
  (bind `127.0.0.1`, variáveis mortas removidas), com teste-contrato
  do bind. Depois, #35 (primeira execução) e cobertura do gateway.
  Merge deste PR preservando commits, branch apagada e issue #36
  encerrada no fechamento, conforme autorização de Isma de
  2026-12-31.
