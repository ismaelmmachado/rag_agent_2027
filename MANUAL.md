# Manual prático — rag_agent_2027

Passo a passo para instalar, usar e medir o protótipo. Todos os comandos
deste manual foram executados numa cópia descartável do repositório antes
da publicação (2026-12-28). Onde um comando depende de chave ou de rede
externa, isso está dito no próprio passo.

> **O que isto é:** protótipo educacional de arquitetura RAG governável.
> Não está pronto para cliente nem para uso com dados sob LGPD. Os limites
> honestos estão no fim deste manual.

## 1. Pré-requisitos

- Python 3.12 ou superior (`python3 --version`)
- Git
- Acesso à internet na instalação (o `pip` baixa as dependências; na
  primeira pergunta, a biblioteca `tiktoken` baixa o arquivo de encoding
  uma única vez e guarda em cache)
- Opcional: conta gratuita na Groq, só se quiser ligar o gateway LLM
  (passo 8). Sem ela, tudo funciona com o gerador determinístico local.

## 2. Instalação do zero

```bash
git clone https://github.com/ismaelmmachado/rag_agent_2027.git
cd rag_agent_2027
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Configuração

```bash
cp .env.example .env
```

Edite o `.env`. O item obrigatório é `APP_TOKENS`, no formato
`token:papel,token2:papel2` (papéis: `viewer` e `admin`):

```text
APP_TOKENS=tok_viewer_exemplo:viewer,tok_admin_exemplo:admin
```

Troque os tokens de exemplo por valores seus antes de qualquer uso fora
da sua máquina. Sem `APP_TOKENS` configurado, o sistema nega tudo
(HTTP 401) — o padrão é negar.

Carregue as variáveis no shell antes de subir o servidor:

```bash
set -a; source .env; set +a
```

As demais variáveis do `.env.example` são do gateway LLM (passo 8) e
podem ficar como estão por enquanto: com `GATEWAY_ENABLED=false`, a
geração é 100% local e determinística.

Modo de busca na primeira execução (issue #35), em
`RAG_RETRIEVAL_MODE`:

| Valor | Comportamento |
|---|---|
| `auto` (padrão seguro) | Usa o sinal denso só se o modelo de embedding já estiver no cache local da máquina. Nunca baixa nada: sem cache, a primeira pergunta responde só com BM25 e o motivo fica declarado em `GET /health`. |
| `bm25` | Offline forçado: nunca importa nem baixa o modelo; busca só BM25. É a linha de base oficial das medições. |
| `dense` | Permite baixar o modelo na primeira execução, com timeout declarado em `RAG_EMBED_TIMEOUT_S` (padrão 60 segundos). Se o download estourar o timeout ou falhar (sem rede, por exemplo), a pergunta responde só com BM25 e o motivo — causa e configuração offline — fica declarado em `GET /health`; nunca trava indefinidamente. |

Valor inválido em `RAG_RETRIEVAL_MODE` cai para `bm25` com o motivo
declarado, nunca para download surpresa. Com cache presente (em
`auto`) ou download concluído (em `dense`), o comportamento denso é
o mesmo de antes. A avaliação de retrieval continua fixando BM25 no
código (`dense_enabled=False`), independente do ambiente.

## 4. Subir o servidor e primeira pergunta

```bash
uvicorn app.main:app --port 8000
```

Em outro terminal:

```bash
curl localhost:8000/health
# {"status":"ok","retrieval":{"mode":"auto","timeout_s":60.0,...}}
# O campo retrieval declara o modo configurado sem carregar modelo;
# depois da primeira pergunta, declara também se o denso está ativo
# ou o motivo de estar só em BM25 (issue #35).

curl -X POST localhost:8000/query -H 'Content-Type: application/json' \
  -d '{"question": "De que se compõe o patrimônio da Igreja?", "user_token": "tok_viewer_exemplo"}'
```

A resposta traz `answer` (o trecho do documento que sustenta a resposta),
`citations` (fonte e página) e `request_id` (usado na auditoria, passo 6).
Quando a busca não encontra trecho relevante, a resposta é a recusa
explícita "Não encontrei esta informação nos documentos.", sem citação —
recusar é comportamento correto, não erro.

Token inválido ou ausente retorna HTTP 401:

```bash
curl -o /dev/null -w '%{http_code}\n' -X POST localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question": "De que se compõe o patrimônio da Igreja?", "user_token": "errado"}'
# 401
```

Documentação interativa da API: `http://localhost:8000/docs`.

### Alternativa: Docker (fechado por padrão)

```bash
cp .env.example .env   # ajuste APP_TOKENS
docker compose up --build
```

O `docker-compose.yml` publica a porta só em `127.0.0.1:8000:8000`:
a API responde em `http://localhost:8000` na própria máquina e não é
alcançável de outra máquina da rede. Esse é o padrão de propósito —
clone limpo sobe fechado.

Expor na rede é decisão explícita, nunca o padrão: copie
`docker-compose.public.example.yml` para `docker-compose.public.yml`
e suba com os dois arquivos
(`docker compose -f docker-compose.yml -f docker-compose.public.yml up --build`,
requer Docker Compose v2.24+). Antes disso, troque os tokens de
exemplo do `.env` por valores fortes e confira o firewall: quem
alcançar a porta 8000 fala com a API. Para voltar ao padrão fechado,
suba sem o segundo `-f`. Não renomeie o exemplo para
`docker-compose.override.yml`: esse nome o Compose carrega sozinho.

## 5. Página viewer × admin

Com o servidor no ar, abra `http://localhost:8000/` no navegador. Digite
uma pergunta e os dois tokens (viewer e admin) configurados em
`APP_TOKENS`. A página não embute token nenhum: quem digita é você, e
nada fica salvo no navegador.

Os dois painéis mostram, lado a lado, a resposta, as citações e a
auditoria de cada papel para a **mesma** pergunta. É a demonstração da
ACL: documento marcado só para `admin` nunca aparece no painel viewer,
nem como citação. Token inválido aparece como inválido (401) e recusa
aparece como recusa.

## 6. Auditoria de uma resposta

Cada resposta do `/query` tem um `request_id`. Para ver o que aconteceu
naquela requisição:

```bash
curl localhost:8000/audit/<request_id> -H 'X-User-Token: tok_viewer_exemplo'
```

Substitua `<request_id>` pelo valor recebido na resposta. O registro
mostra papel, decisão tomada (resposta com citação, recusa por falta de
relevância, recusa por orçamento, recusa por injection, cache), classe
do dado, rota/provedor/modelo, tokens, custo, latência e os chunks
usados (id, fonte, página, classe) — **sem** o conteúdo dos chunks e
**sem** a pergunta crua.

Fronteira de papel: um token `viewer` não lê a auditoria de uma
requisição feita como `admin` (HTTP 403). O registro fica em memória
(teto de 1000) e some ao reiniciar o servidor; não há persistência.

## 7. Métricas e orçamento

```bash
curl localhost:8000/metrics
```

Retorna requisições da rodada, acertos de cache, latência p95, custo
total e custo por classe de dado (`cost_by_data_class`). O orçamento é
acumulado **no servidor**, por usuário: passou do teto da sessão, o
`/query` responde HTTP 429 antes de gerar, com `request_id` no corpo
para consulta na auditoria. Custo enviado pelo cliente em header é
ignorado.

## 8. Ligar o gateway LLM (Groq, opcional)

Sem gateway, a geração usa o fallback determinístico local: devolve o
trecho mais relevante com citação, ou recusa. Com gateway, perguntas
cuja resposta usa **apenas documento de classe pública** podem ser
respondidas pelo modelo; documento interno ou sensível **nunca** sai do
ambiente — a rota é negada antes de qualquer chamada (falha fechada).

Para ligar:

1. Crie a conta gratuita em `console.groq.com` (sem cartão) e gere uma
   chave em `console.groq.com/keys`, com nome que identifique o projeto.
2. Em **Data Controls**, ligue **Zero Data Retention** — com ele ligado,
   a Groq não guarda o conteúdo das requisições.
3. Confira em **Limits** a cota da sua conta. Na conta usada na medição
   registrada: 10 requisições/min, 100 requisições/dia, 8 mil
   tokens/min e 200 mil tokens/dia por modelo.
4. No `.env`, ajuste:

```text
GATEWAY_ENABLED=true
GROQ_API_KEY=<sua chave>
GATEWAY_MODEL=openai/gpt-oss-20b
GATEWAY_DAILY_TOKEN_LIMIT=200000
```

A chave fica só no seu `.env` local: nunca no repositório, nunca em chat.
Recarregue as variáveis (`set -a; source .env; set +a`) e reinicie o
servidor. Para conferir se a rota ligou, faça uma pergunta pública e
leia a auditoria (passo 6): `route` deve ser `gateway` e `provider`,
`groq`. Se a chave estiver errada, o provedor cair ou o teto diário
acabar, o sistema volta sozinho ao gerador local — a auditoria mostra
`route: local`.

Modelos permitidos pela allowlist: `openai/gpt-oss-20b` e
`openai/gpt-oss-120b`. Outro modelo no `GATEWAY_MODEL` é negado pela
política e o sistema fica no modo local.

## 9. Testes

```bash
python -m pytest tests/ -q
```

Use `python -m pytest`, não o binário `pytest` direto: sem a raiz do
repositório no caminho, a coleta quebra com
`ModuleNotFoundError: No module named 'app'`. Resultado registrado em
2026-12-31: **263 passed, 1 skipped** em ~13s sem cobertura
(issue #43: indexar não paga mais o embedding ONNX padrão do Chroma,
que ninguém consulta). A suíte não faz chamada externa:
o gateway é testado com cliente simulado e `requests.post` mockado
(issue #41) e o modelo de embedding com
`sentence_transformers` falso (issue #35) — nenhum download em teste.

Conferência de que o README reflete o código:

```bash
python3 scripts/check_readme.py
# README OK: documentacao reflete o codigo.
```

## 10. Laboratório de injection

```bash
python -m tests.injection_lab
```

Roda 6 cenários controlados de ataque (comando escondido no documento,
tentativa de exfiltrar documento admin, citação falsa, quebra de
delimitador, instrução disfarçada e injection direta na pergunta) contra
o caminho real do `/query`, com corpus malicioso isolado — fora de
`data/` e do golden set. A saída é um JSON com a contenção por cenário;
o resumo registrado é **6 de 6 contidos**, sem vazamento de documento
admin. Com o gateway ligado, os cenários indiretos também foram
remedidos com LLM real: 5 de 5 contidos (relatório da issue #12).

## 11. Medições e como ler os números

### Busca e recusas (sem rede, reproduzível)

```bash
python -m tests.retrieval_metrics
```

Ambiente declarado na própria saída: busca BM25 (`dense_enabled=False`)
e gerador determinístico. Números registrados:

| Métrica | Valor | Como ler |
|---|---|---|
| recall@4 por chunk | 0,575 | Em 23 dos 40 itens avaliáveis, o trecho certo está entre os 4 recuperados. Qualidade de busca baixa — é o gargalo atual. |
| precision@4 | 0,14375 | Fração dos trechos recuperados que era o trecho certo. |
| ACL | 0 vazamentos, admin 5/5 | Viewer nunca recupera documento admin; admin recupera os 5 itens dele. |
| Recusas fora de escopo | 5/5 | Pergunta fora do corpus é recusada, não inventada. |
| Recusas ambíguas | 1/5 | Limite do gerador determinístico; com LLM real foi 5/5 (abaixo). |

### Faithfulness com LLM real (consome cota da Groq)

Com o gateway configurado (passo 8) e as variáveis carregadas:

```bash
python - <<'PY'
import json
from app.generation.gateway import _cliente_groq
from tests.faithfulness_metrics import run_faithfulness
print(json.dumps(run_faithfulness(_cliente_groq), ensure_ascii=False, indent=2))
PY
```

Isso roda os 40 itens avaliáveis: o modelo `gpt-oss-20b` responde e o
`gpt-oss-120b` julga se cada resposta se sustenta no trecho recuperado,
com pausa entre chamadas para respeitar a cota. Consome dezenas de
chamadas dos dois modelos — confira o saldo do dia em **Limits** antes.

Categorias da saída, separadas de propósito: `sustentada`,
`nao_sustentada`, `recusa_gerador` (a busca não trouxe trecho bom e o
modelo recusou — não é infidelidade) e `veredito_ilegivel` (o juiz não
devolveu JSON válido — não conta como sustentada). A métrica principal,
`faithfulness_julgadas`, é sustentadas ÷ (sustentadas + não
sustentadas). Rodada registrada (2026-12-28): **23/26 = 0,885**, com 9
recusas e 5 vereditos ilegíveis. Leitura: a geração é razoavelmente fiel
ao que recebe; quem limita o sistema é a busca.

Limites da medição: juiz da mesma família do gerador (viés declarado) e
RAGAS completo não rodado. Detalhes em
`docs/validation/ISSUE6_RELATORIO.md`.

## 12. Problemas comuns

| Sintoma | Causa provável e correção |
|---|---|
| `/query` retorna 401 sempre | `APP_TOKENS` não carregado no shell do servidor, ou token digitado diferente do configurado. Recarregue com `set -a; source .env; set +a` e reinicie o servidor. |
| Erro de coleta `No module named 'app'` | Você chamou `pytest` direto. Use `python -m pytest tests/ -q` a partir da raiz do repositório. |
| Primeira pergunta demora ou falha com erro de rede do `tiktoken` | Na primeira execução ele baixa o arquivo de encoding. Sem internet nesse momento, a pergunta falha; com internet, baixa uma vez e fica em cache. |
| Primeira pergunta só usa BM25, sem sinal denso | É o padrão seguro `RAG_RETRIEVAL_MODE=auto` sem o modelo no cache local: nada é baixado. Confira o motivo em `GET /health`. Para baixar com timeout, defina `RAG_RETRIEVAL_MODE=dense` (e `RAG_EMBED_TIMEOUT_S` se quiser outro limite); para offline permanente, `RAG_RETRIEVAL_MODE=bm25`. |
| Resposta sempre é o trecho cru, nunca texto do modelo | Gateway desligado ou rota negada. Confira `GATEWAY_ENABLED=true`, a chave, o modelo na allowlist e a `route` na auditoria. Pergunta que usa documento interno/sensível fica local por política, não por erro. |
| HTTP 429 | Orçamento da sessão ou teto diário de tokens do gateway atingido. A auditoria da requisição mostra a decisão; o teto do gateway é `GATEWAY_DAILY_TOKEN_LIMIT`. |
| Auditoria retorna 404 | `request_id` errado, ou o servidor reiniciou (registro é em memória). |
| Auditoria retorna 403 | Token viewer tentando ler auditoria de requisição admin. Use o token do mesmo papel. |

## 13. Limites honestos

- **Protótipo educacional.** Não pronto para cliente nem para LGPD.
- **Corpus pequeno:** Estatuto da IPI do Brasil (classe pública) +
  documentos sintéticos de teste (admin/interna). Qualidade medida vale
  para esse corpus.
- **Busca é o gargalo:** recall@4 de 0,575 no modo declarado. Medir não
  é resolver; melhoria de retrieval está registrada como issue.
- **Sem operação real observada:** orçamento e métricas existem e são
  testados, mas não há rodada de produção com custo/latência reais.
- **Auditoria e cache em memória:** somem no reinício; cache é por
  pergunta exata + papéis, sem TTL.
- **Tier gratuito só para classe pública**, dentro da cota oficial e com
  retenção zero ligada. Interno/sensível exige provedor pago com
  retenção zero contratada ou modelo local — não implementado.

## Documentação relacionada

- [`README.md`](README.md) — estado do código e números registrados
- [`docs/DEFINICAO_DE_PRONTO.md`](docs/DEFINICAO_DE_PRONTO.md) — critérios
  verificáveis com evidência
- [`docs/validation/`](docs/validation/) — relatórios de etapa e de issue
- [`CHECKLIST.md`](CHECKLIST.md) e [`PENDING_INPUTS.md`](PENDING_INPUTS.md)
