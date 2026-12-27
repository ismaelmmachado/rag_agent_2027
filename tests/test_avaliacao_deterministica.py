# Ref: Etapa 6R / divergência de validação do PR #11 (84a9d16)
# A avaliação precisa ser reproduzível em qualquer ambiente: o número
# não pode depender de sentence-transformers instalado (denso muda o
# retrieval) nem de chave de LLM presente (modelo responde no lugar do
# gerador determinístico, com não determinismo entre rodadas).
# No ambiente do validador: recusas fora 3/5 no comando e 4/5 no teste;
# no CI e no ambiente de Zeus: 5/5. Estes testes fixam o modo declarado.
import tempfile

import app.generation.generate as gen
from app.retrieval.hybrid import HybridRetriever
from tests.retrieval_metrics import run_retrieval_metrics


def test_avaliacao_ignora_llm_presente_no_ambiente(monkeypatch):
    """Com LLM disponível respondendo sempre, a avaliação continua
    medindo o gerador determinístico declarado: fora de escopo 5/5.
    No código anterior, este teste falha (recusas caem para 0)."""
    monkeypatch.setattr(
        gen, "_llm_call",
        lambda user_prompt, system_prompt="": "Resposta do modelo.",
    )
    metricas = run_retrieval_metrics()
    assert metricas["ambiente"]["geracao"].startswith("deterministica")
    assert metricas["recusas"]["fora_do_escopo"]["recusas_corretas"] == 5


def test_dense_desligado_nao_depende_de_dependencia_opcional():
    """dense_enabled=False: BM25 puro declarado, sem importar nem usar
    sentence-transformers mesmo se ele estiver instalado."""
    retriever = HybridRetriever(
        persist_dir=tempfile.mkdtemp(), dense_enabled=False
    )
    assert retriever.dense_available is False
    assert retriever._embed_texts(["qualquer texto"]) == []


def test_gerador_sem_llm_recusa_fora_de_escopo(monkeypatch):
    """use_llm=False nunca chama o modelo, mesmo com chave no ambiente."""
    def _explode(user_prompt, system_prompt=""):
        raise AssertionError("LLM não deveria ser chamado")

    monkeypatch.setattr(gen, "_llm_call", _explode)
    resultado = gen.generate_answer(
        question="Como está o dólar hoje?",
        context_chunks=[{
            "content": "O presbitério reúne-se ordinariamente.",
            "source": "estatuto_ipi.pdf",
            "page_number": 1,
        }],
        use_llm=False,
    )
    assert resultado["generator"] == "recusa-sem-relevancia"
