> **ARQUIVADO em 2026-12-31 (issue #36).** Documento histórico, não descreve o estado atual: mandava chave OpenAI, caminho removido na issue #12; o guia vigente é o MANUAL.md. Estado vigente: README.md, CHECKLIST.md e MANUAL.md.

# Deployment para Comunidade (Igreja Presbiteriana Independente)

> Guia prático de instalação do projeto `rag_agent_2027` para apoiar uma comunidade religiosa.

## O que você precisa ter

| Item | Onde | Como conseguir |
|---|---|---|
| Servidor Linux (ou Raspberry Pi) | qualquer máquina com Docker ou Python 3.12 | doação de membros / máquina antiga da igreja |
| Chave OpenAI | `.env` | conta OpenAI + créditos (ou doação de membros) |
| Documentos da igreja | `data/church/` | bíntimas, atas, políticas, boletins (PDFs) |
| golden_set.json | `data/golden_set.json` | 50 perguntas frequentes da comunidade |
| OPENAI_API_KEY | `.env` | ver `.env.example` |

## Estrutura de pastas para a igreja

```
/igreja_rag/
├── app/                    # código do projeto (clone do repo)
├── data/
│   ├── church/             # documentos da igreja (PDFs)
│   └── golden_set.json     # perguntas frequentes
├── .env                    # chave OpenAI (copie .env.example)
├── chroma_db/              # banco vetorial (gerado na ingestão)
├── docker-compose.yml      # subir com um comando
└── baseline.json           # baseline comportamental
```

## Passos de instalação

```bash
# 1. Clone o projeto
git clone https://github.com/ismaelmmachado/rag_agent_2027.git igreja_rag
cd igreja_rag

# 2. Configure a chave
cp .env.example .env
# edite .env com sua chave OPENAI_API_KEY

# 3. Coloque os documentos da igreja em data/church/
cp seus_documentos.pdf data/church/

# 4. Suba com docker (ou instale dependências localmente)
docker-compose up -d --build

# 5. Verifique saúde
curl http://localhost:8000/health
```

## Instalação local (sem Docker)

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Usuários sugeridos (roles)

| Role | Quem | Acesso |
|---|---|---|
| visitor | visitantes da igreja | documentos públicos |
| member | membros | documentos da comunidade |
| leader | liderança | documentos restritos |
| admin | administradores | tudo |

## Perguntas frequentes (exemplos para golden_set)

- "Qual a frequência dominical?" (facil)
- "Como realizar um pedido de casamento?" (media)
- "Quais os requisitos para batismo?" (media)
- "Quem lidera o grupo de jovens?" (facil)
- "Posso usar o salão para eventos?" (ambiguo)
- "Qual o valor do dízimo?" (fora_do_escopo)

## Custos esperados

- **Custo por sessão:** limitado a US$ 0.05 (`SESSION_BUDGET_LIMIT`)
- **Custo por query:** < US$ 0.005 com cache (perguntas repetidas custam zero)
- **Chave OpenAI:** planos pay-as-you-go (doação mensal dos membros)

## Segurança

- ACL por papel (visitor/member/leader/admin)
- Prompt injection bloqueado (10 payloads testados)
- Ações de risco pausam com `PENDING_HITL` (aprovação humana)
- Traces JSON auditáveis por requisição

## Validação

```bash
pytest tests/           # 25 testes
python3 scripts/check_readme.py   # docs refletem código
pytest --cov=app        # cobertura
```
