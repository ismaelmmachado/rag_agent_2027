# Ref: plano de correção / Etapa 9R — reranker: prova de ganho ou remoção.
"""Medição reproduzível com/sem reranker sobre o golden set.

Ambiente declarado e fixado: BM25 (dense_enabled=False), sem LLM.
Split treino/teste determinístico e estratificado por dificuldade
(alternando dentro de cada grupo, ids ordenados): o modelo só treina
nos itens de treino; os números reportados são do conjunto de teste,
fora do treino. Nenhum tuning sobre o teste: features e hiperparâmetros
são os do componente existente (RerankerMLP), fixados antes da medição.

Se app/retrieval/reranker.py não existir (decisão de remoção), o cenário
"com reranker" não é mais reproduzível por este comando e retorna None;
os números medidos antes da remoção ficam registrados no relatório da
etapa e no checkpoint da issue.
"""
import json
import os
import re
import tempfile
import time
from collections import defaultdict

from app.ingestion.loader import ingest_document
from app.retrieval.hybrid import HybridRetriever
from tests.retrieval_metrics import CORPUS_SOURCES

K = 4
CANDIDATOS = 20
ADMIN_IDS = {f"gs{n}" for n in range(51, 56)}


def _split(items):
    grupos = defaultdict(list)
    for item in items:
        grupos[item["dificuldade"]].append(item)
    treino, teste = [], []
    for grupo in grupos.values():
        for idx, item in enumerate(sorted(grupo, key=lambda i: i["id"])):
            (treino if idx % 2 == 0 else teste).append(item)
    return treino, teste


def _features(pergunta, candidatos):
    qt = set(re.findall(r"\w+", pergunta.lower()))
    linhas = []
    for rank, c in enumerate(candidatos):
        ct = set(re.findall(r"\w+", c["content"].lower()))
        linhas.append([
            c["bm25_score"],
            c["score"],
            rank / CANDIDATOS,
            len(qt & ct) / max(len(qt), 1),
            float(len(qt & ct)),
            min(len(c["content"].split()) / 500, 2.0),
            c["page_number"] / 100,
        ])
    return linhas


def _relevante(item, chunk):
    from tests.retrieval_metrics import chunk_matches_ref

    return any(
        chunk_matches_ref(chunk, ref)
        for ref in item["chunks_fonte_esperados"]
    )


def _avaliar(retriever, itens, modelo=None, repeticoes=3):
    hits = 0
    tempos = []
    for _ in range(repeticoes):
        inicio = time.perf_counter()
        for item in itens:
            if modelo is None:
                top = retriever.retrieve(item["pergunta"], k=K, user_role="viewer")
            else:
                candidatos = retriever.retrieve(
                    item["pergunta"], k=CANDIDATOS, user_role="viewer")
                scores = modelo.predict(_features(item["pergunta"], candidatos))
                ordenados = [c for _, c in sorted(
                    zip(scores, candidatos), key=lambda p: p[0], reverse=True)]
                top = ordenados[:K]
            if _ == 0 and any(_relevante(item, c) for c in top):
                hits += 1
        tempos.append((time.perf_counter() - inicio) / len(itens) * 1000)
    n = len(itens)
    return {
        "itens": n,
        "hits": hits,
        "recall_at_k": hits / n if n else 0.0,
        "precision_at_k": hits / (n * K) if n else 0.0,
        "latencia_ms_media": sorted(tempos)[len(tempos) // 2],
    }


def run_reranker_metrics():
    with open("data/golden_set.json", encoding="utf-8") as f:
        golden = json.load(f)
    avaliaveis = [
        i for i in golden
        if i["chunks_fonte_esperados"] and i["papel"] == "viewer"
        and i["id"] not in ADMIN_IDS
    ]
    treino, teste = _split(avaliaveis)

    chunks = []
    for source, (path, roles) in CORPUS_SOURCES.items():
        chunks.extend(ingest_document(path, allowed_roles=roles, source=source))
    retriever = HybridRetriever(persist_dir=tempfile.mkdtemp(), dense_enabled=False)
    retriever.index_documents(chunks)

    sem = _avaliar(retriever, teste, modelo=None)

    com = None
    if os.path.exists("app/retrieval/reranker.py"):
        from app.retrieval.reranker import RerankerMLP
        X, y = [], []
        for item in treino:
            candidatos = retriever.retrieve(
                item["pergunta"], k=CANDIDATOS, user_role="viewer")
            X.extend(_features(item["pergunta"], candidatos))
            y.extend(1.0 if _relevante(item, c) else 0.0 for c in candidatos)
        modelo = RerankerMLP()
        modelo.fit(X, y)
        com = _avaliar(retriever, teste, modelo=modelo)

    return {
        "ambiente": {
            "retrieval": "bm25 (dense_enabled=False)",
            "geracao": "nenhuma (medição de retrieval)",
            "candidatos_rerank": CANDIDATOS,
            "split": "estratificado por dificuldade, alternado por id",
        },
        "unidade": "chunk",
        "k": K,
        "treino_ids": sorted(i["id"] for i in treino),
        "teste_ids": sorted(i["id"] for i in teste),
        "sem_reranker": sem,
        "com_reranker": com,
    }


if __name__ == "__main__":
    print(json.dumps(run_reranker_metrics(), indent=2, ensure_ascii=False))
