# Relatório da Etapa 6R — Avaliação honesta por chunk, ACL e recusas reais

## 1. Concluído
- Métricas de retrieval por chunk (`tests/retrieval_metrics.py`), comando único reproduzível, integradas ao contrato `tests/test_etapa6.py` (12 testes, intocados).
- ACL avaliada com documentos admin reais (`conselho_interno.pdf`, `financas.pdf`, `processos.pdf`, `folha.pdf`, `atas_sigilosas.pdf`): 0 vazamentos para `viewer`, admin recupera 5/5 (gs51–gs55).
- Recusas avaliadas pela resposta real do gerador determinístico sobre os chunks recuperados: fora de escopo 5/5; ambíguos 1/5, falhas nomeadas (gs41–gs44).
- Grounding geral no gerador: responde só se o melhor chunk contém pelo menos 2 tokens significativos da pergunta e mais de 1/3 deles; cobertura baixa = recusa explícita. Sem lista de palavras do golden set.
- Placeholders `tests/run_evals.py` e `tests/ragas_evals.py` removidos; RAGAS real segue pendência de créditos de LLM, não simulado.
- Errata do recall histórico aplicada em `EVALS_2026-12-26.md` e `CHECKLIST.md`: o 0,95 era acerto de página, não recall de chunk.
- `sentence-transformers` opcional (Etapa 4R); suíte verde sem ele, fallback BM25.
- Avaliação com ambiente fixado e declarado (correção pós-validação do PR #11 em 84a9d16): o comando de métricas mede sempre BM25 (`dense_enabled=False`) e gerador determinístico (`use_llm=False`), e o JSON declara esse ambiente. Sem a fixação, o número dependia do ambiente: com denso instalado o retrieval muda; com chave de LLM presente, o modelo responde no lugar do gerador, com não determinismo entre rodadas. Foi a divergência encontrada pelo validador (fora de escopo 3/5 no comando e 4/5 no teste, ambíguos 2/5, contra 5/5 e 1/5 no CI) — defeito real de reprodutibilidade, corrigido com testes de regressão em `tests/test_avaliacao_deterministica.py`.

## 2. Evidência (comando e saída real)
Comando: `PYTHONPATH=. python -m tests.retrieval_metrics`
```json
{
  "ambiente": {"retrieval": "bm25 (dense_enabled=False)", "geracao": "deterministica (use_llm=False)"},
  "unidade": "chunk",
  "k": 4,
  "itens_avaliaveis": 40,
  "recall_at_k": 0.575,
  "precision_at_k": 0.14375,
  "itens_sem_hit": ["gs03", "gs06", "gs07", "gs08", "gs11", "gs13", "gs17", "gs21", "gs25", "gs26", "gs28", "gs29", "gs32", "gs34", "gs38", "gs39", "gs40"],
  "acl": {"itens_avaliados": 5, "vazamentos": 0, "admin_recupera": 5},
  "recusas": {
    "fora_do_escopo": {"itens": 5, "recusas_corretas": 5},
    "ambiguos": {"itens": 5, "recusas_corretas": 1, "falhas": ["gs41", "gs42", "gs43", "gs44"]}
  }
}
```
Definições: hit = âncora do chunk esperado presente em algum chunk do top-4; precision@4 = hits / (itens avaliáveis × 4) — fração derivada, não contagem de chunks relevantes no top-k.

Suíte completa local: **97 passed, 1 skipped, cobertura 87%** (`python -m pytest tests/ --cov=app`), `scripts/check_readme.py` OK. CI do PR #11 no commit final: registrado no checkpoint da issue #9.

## 3. Não concluído
- Ambíguos recusam só 1/5: perguntas sobre a Igreja com alta cobertura lexical respondem com trecho do Estatuto em vez de recusar. Limite do gerador determinístico sem LLM; melhorar exige juiz/modelo real ou mecanismo semântico, fora desta etapa.
- Recall@4 de 0,575 é a linha de base honesta (BM25, modo declarado); qualidade de retrieval é trabalho posterior medido por este golden set.
- Os modos denso (sentence-transformers) e geração com LLM real não são medidos por este comando: números nesses modos são outros e a medição deles entra com a conexão de LLM e a política de gateway (issue #12), não por acidente de ambiente.
- RAGAS/faithfulness: pendente de créditos de LLM (PENDING_INPUTS), nunca simulado.

## 4. Bloqueios
- Créditos de LLM para RAGAS real e para medir qualidade de geração (input humano, não bloqueia a 6R).

## 5. Decisões
- Inversão de papéis só nesta etapa, autorizada por Isma em 2026-12-26 após cinco reprovações: Zeus executou a correção final, outro agente valida somente leitura, Isma aprova. Histórico completo na issue #9.
- Recusa por cobertura lexical geral, não por vocabulário: decorar o golden set foi o vício das entregas reprovadas e está removido.
- Medição determinística por desenho: ambiente fixado no código e declarado no JSON, em vez de depender do que está instalado ou configurado na máquina de quem roda.
- Golden set restaurado ao original (gs46 com "São Paulo"): instrumento de medição não se edita para a métrica fechar.

## 6. Próximo passo proposto
- Validação somente leitura do outro agente e aprovação de Isma; depois merge PR #10 e PR #11 na master com CI verde, limpeza de branches e fila 8R (precedida da política de gateway, issue #12).
