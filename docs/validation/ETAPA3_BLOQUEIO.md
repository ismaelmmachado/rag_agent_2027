# Etapa 3 — Registro de bloqueio (Fatia vertical real em /query)

Data: 2026-12-26 · Plano: `docs/rag-agent-2027-plano-correcao.md` (Etapa 3)

## Motivo do bloqueio

A Etapa 3 exige **LLM configurado e funcional** no caminho normal de /query
(resposta fundamentada com citações, recusa explícita fora de escopo). Estado atual:

- OpenRouter free: modelos que aceitam chamada são reasoning (`content: None`);
  demais `:free` retornam 429 (cota diária esgotada) — ver `FASE4_STATUS.md`
- OpenAI: chave presente, sem créditos (erro 429)

## Desbloqueio (qualquer um)

1. Créditos pagos no OpenRouter/OpenAI
2. LLM local via Ollama (gratuito, offline)
3. Reset da cota diária free + modelo não-reasoning que retorne content

## Decisão registrada (aprovada pelo Isma)

Executar a **Etapa 4 antes** enquanto a 3 está bloqueada, porque:
- A Etapa 4 é pré-requisito de qualidade da Etapa 3 (o /query consome o retrieval)
- A Etapa 4 não exige LLM (fusão de ranking, ACL, reindexação são determinísticas)
- Não há medição em curso (sem risco de contaminação de validação)

A Etapa 3 **não está pulada nem concluída** — está bloqueada, documentada, e
será executada no desbloqueio do LLM, consumindo o retrieval corrigido da Etapa 4.
