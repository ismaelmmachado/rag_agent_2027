# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 4R
# Ref: ARCHITECTURE.md / RF-02
# Ref: EVALUATION_FINOPS.md
# Ref: issue #35 — primeira execução sem travar no download do modelo
import hashlib
import logging
import math
import os
import threading
from typing import Optional

import chromadb
from rank_bm25 import BM25Okapi

logger = logging.getLogger(__name__)

# Fator de expansão de candidatos: busca 5x mais candidatos que k
# antes de aplicar ACL, para evitar "fome de top-k" (Etapa 4)
CANDIDATE_EXPANSION = 5

# Modelo de embeddings semânticos real (local, não-chamada externa à API)
EMBED_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# Primeira execução previsível (issue #35): o modo vem de
# RAG_RETRIEVAL_MODE e o padrão é seguro, sem download.
#   bm25  — offline forçado: nunca importa nem baixa o modelo.
#   auto  — padrão: denso só se o modelo já estiver no cache local
#           (local_files_only=True); sem cache, BM25 declarado.
#   dense — download permitido, com timeout declarado
#           RAG_EMBED_TIMEOUT_S; estouro ou erro cai para BM25 com
#           motivo nomeando a causa e a configuração offline.
RETRIEVAL_MODES = ("bm25", "auto", "dense")
DEFAULT_RETRIEVAL_MODE = "auto"
DEFAULT_EMBED_TIMEOUT_S = 60.0


def resolve_retrieval_mode(dense_enabled=None):
    """Resolve (modo, detalhe) sem carregar modelo nenhum.

    dense_enabled=False (avaliação, Etapa 6R) vence o ambiente e fixa
    BM25; dense_enabled=True explícito pede denso com download
    controlado; None lê RAG_RETRIEVAL_MODE (padrão auto). Valor
    inválido cai para BM25 declarado, nunca para download surpresa.
    """
    if dense_enabled is False:
        return "bm25", "BM25 fixado por dense_enabled=False (avaliação)"
    if dense_enabled is True:
        return "dense", "denso explícito (dense_enabled=True), download com timeout"
    bruto = os.getenv("RAG_RETRIEVAL_MODE", "").strip().lower()
    if not bruto:
        return DEFAULT_RETRIEVAL_MODE, (
            "padrão auto: denso só com modelo já no cache local, sem download")
    if bruto in RETRIEVAL_MODES:
        return bruto, f"RAG_RETRIEVAL_MODE={bruto}"
    return "bm25", (
        f"RAG_RETRIEVAL_MODE={bruto!r} inválido (válidos: bm25, auto, "
        "dense); usando BM25 offline. Corrija a variável ou defina "
        "RAG_RETRIEVAL_MODE=bm25")


def resolve_embed_timeout_s():
    """Timeout declarado do carregamento/download do modelo (só dense)."""
    bruto = os.getenv("RAG_EMBED_TIMEOUT_S", "").strip()
    try:
        valor = float(bruto)
    except ValueError:
        return DEFAULT_EMBED_TIMEOUT_S
    return valor if valor > 0 else DEFAULT_EMBED_TIMEOUT_S


def _chunk_id(content: str, source: str, page_number) -> str:
    """ID estável de chunk: hash de conteúdo + fonte + página."""
    raw = f"{source}|{page_number}|{content}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def _cosine(a, b) -> float:
    """Cosseno entre dois vetores normalizados; resultado em 0..1."""
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


class HybridRetriever:
    def __init__(self, weights=(0.6, 0.4), persist_dir="./chroma_db",
                 dense_enabled=None):
        # dense_enabled=False fixa o modo BM25 mesmo com sentence-transformers
        # instalado: a avaliação (Etapa 6R) declara o modo medido e o número
        # não pode depender de dependência opcional presente no ambiente.
        # None (caminho do /query) lê RAG_RETRIEVAL_MODE, padrão auto
        # seguro sem download (issue #35).
        self.retrieval_mode, self._mode_detail = resolve_retrieval_mode(
            dense_enabled)
        self.dense_enabled = self.retrieval_mode != "bm25"
        self.embed_timeout_s = resolve_embed_timeout_s()
        self.weights = weights  # (denso, esparso) — usados de fato na fusão
        self.client = chromadb.PersistentClient(path=persist_dir)
        try:
            self.collection = self.client.get_collection("docs")
        except Exception:
            self.collection = self.client.create_collection("docs")
        # Modelo de embeddings semânticos real (lazy carregamento).
        # sentence-transformers é dependência OPCIONAL (puxa torch):
        # sem ela, dense_available=False e a fusão usa só BM25.
        self._embed_model = None
        self.dense_available = self.dense_enabled
        self._dense_detail = self._mode_detail
        # Embeddings densos em memória, alinhados com self.bm25_corpus
        self.dense_embeddings = []
        # Reconstrói BM25/ACL do estado persistido (Etapa 4R: reinício)
        self.rebuild_from_persisted()

    def retrieval_status(self) -> dict:
        """Ambiente de retrieval declarado (issue #35): modo configurado,
        se o denso está de fato disponível, modelo, timeout e o motivo
        em linguagem clara — sem carregar modelo nenhum."""
        return {
            "mode": self.retrieval_mode,
            "dense_available": self.dense_available,
            "embed_model": EMBED_MODEL_NAME,
            "timeout_s": self.embed_timeout_s,
            "detalhe": self._dense_detail,
        }

    # ---------- embeddings semânticos (real) ----------

    def _load_embed_model(self):
        from sentence_transformers import SentenceTransformer
        if self.retrieval_mode == "auto":
            # Só cache local: sem cache falha rápido, nunca baixa.
            return SentenceTransformer(
                EMBED_MODEL_NAME, local_files_only=True)
        return SentenceTransformer(EMBED_MODEL_NAME)

    def _ensure_embed_model(self):
        if self._embed_model is not None:
            return self._embed_model
        if self.retrieval_mode != "dense":
            self._embed_model = self._load_embed_model()
            return self._embed_model
        # dense: download permitido, mas a primeira pergunta nunca
        # trava indefinidamente — carrega em thread daemon com o
        # timeout declarado; estouro vira BM25 com motivo claro. A
        # thread pode terminar o download em segundo plano, mas o
        # resultado tardio é descartado nesta instância.
        resultado = {}

        def _carrega():
            try:
                resultado["model"] = self._load_embed_model()
            except BaseException as exc:  # repassa ao chamador
                resultado["error"] = exc

        thread = threading.Thread(target=_carrega, daemon=True)
        thread.start()
        thread.join(self.embed_timeout_s)
        if thread.is_alive():
            raise TimeoutError(
                f"timeout de {self.embed_timeout_s:g}s carregando/baixando "
                f"o modelo {EMBED_MODEL_NAME}")
        if "error" in resultado:
            raise resultado["error"]
        self._embed_model = resultado["model"]
        return self._embed_model

    def _embed_texts(self, texts) -> list:
        if not texts or not self.dense_enabled or not self.dense_available:
            return []
        try:
            model = self._ensure_embed_model()
        except Exception as exc:
            # Sem dependência opcional, sem cache, sem rede ou timeout:
            # declara a causa e segue só com BM25, em vez de travar ou
            # quebrar indexação/reinício (issue #35).
            self.dense_available = False
            if self.retrieval_mode == "auto" and not isinstance(
                    exc, ImportError):
                causa = (f"modelo {EMBED_MODEL_NAME} fora do cache local "
                         f"({type(exc).__name__}: {exc}); modo auto não baixa")
            else:
                causa = f"{type(exc).__name__}: {exc}"
            self._dense_detail = (
                f"denso indisponível — {causa}. Respondendo só com BM25. "
                "Para rodar offline de propósito, defina "
                "RAG_RETRIEVAL_MODE=bm25; para permitir o download com "
                "timeout, RAG_RETRIEVAL_MODE=dense.")
            logger.warning("retrieval denso indisponível: %s",
                           self._dense_detail)
            return []
        self._dense_detail = (
            f"denso ativo ({self._mode_detail}; modelo {EMBED_MODEL_NAME})")
        emb = model.encode(list(texts), convert_to_numpy=True, normalize_embeddings=True)
        return emb.tolist()

    # ---------- reconstrução a partir do Chroma persistido ----------

    def rebuild_from_persisted(self):
        """Reconstrói BM25/ACL a partir do Chroma persistido (Etapa 4R:
        reinício — busca funciona sem nova indexação)."""
        try:
            rows = self.collection.get(include=["metadatas", "documents"])
        except Exception:
            rows = {"ids": [], "documents": [], "metadatas": []}
        ids = rows.get("ids", [])
        docs = rows.get("documents", [])
        metas = rows.get("metadatas", [])
        self.bm25_corpus = list(docs)
        self.bm25_meta = list(metas)
        self.bm25_ids = list(ids)
        self.bm25_roles = [set(m.get("allowed_roles", []) if m else []) for m in metas]
        self.bm25 = BM25Okapi([d.split() for d in self.bm25_corpus]) if self.bm25_corpus else None
        # Re-embede documentos persistidos para denso real no reinício
        self.dense_embeddings = self._embed_texts(self.bm25_corpus) if self.bm25_corpus else []

    # ---------- indexação ----------

    def index_documents(self, chunks: list):
        """Indexa chunks com ID estável (idempotente: reindexar sobrescreve).
        Acumula por documento sem apagar os demais (Etapa 4R)."""
        ids, docs, metadatas = [], [], []
        seen_ids = set()
        for c in chunks:
            source = c.get("source", "unknown")
            page = c.get("page_number", 0)
            content = c["content"]
            cid = _chunk_id(content, source, page)
            if cid in seen_ids:
                continue  # dedup no mesmo lote
            seen_ids.add(cid)
            allowed = c.get("context_political", {}).get("allowed_roles", [])
            if isinstance(allowed, str):
                allowed = [a for a in allowed.split(",") if a]
            ids.append(cid)
            docs.append(content)
            metadatas.append({
                "idx": len(ids) - 1,
                "allowed_roles": list(set(allowed)),
                "source": source,
                "page_number": page,
                # Classe de sensibilidade (Etapa 8R): chunk sem classe
                # declarada assume a mais restritiva, nunca a permissiva.
                "data_class": c.get("data_class") or c.get("context_political", {}).get("data_class") or "sensivel",
            })

        # Reindexação de documento: remove chunks antigos da mesma fonte
        # antes de upsert (Etapa 4R: substitui sem apagar outros documentos)
        fontes_lote = set(c.get("source", "unknown") for c in chunks)
        for f in fontes_lote:
            try:
                self.collection.delete(where={"source": f})
            except Exception:
                pass

        # Idempotência: upsert sobrescreve IDs existentes em vez de duplicar.
        # Embeddings explícitos zerados (issue #43): a coleção Chroma é só
        # persistência de documentos/metadados — a busca é BM25 + denso em
        # memória e ninguém consulta o vetor da coleção (guarda em
        # tests/test_issue43_suite_rapida.py). Sem embeddings explícitos, o
        # Chroma roda o modelo ONNX padrão a cada upsert (~5s para 65
        # chunks, com download implícito na primeira vez) para gravar um
        # vetor descartado. A dimensão 384 é a do modelo padrão, para
        # coleções persistidas antes desta mudança aceitarem o upsert.
        self.collection.upsert(
            ids=ids, documents=docs, metadatas=metadatas,
            embeddings=[[0.0] * 384 for _ in ids],
        )

        # Acumula estado em memória: mantém chunks de outros documentos
        # (Etapa 4R: corpus múltiplo sem perda)
        novos_ids = set(ids)
        kept = []
        for i, cid in enumerate(self.bm25_ids):
            meta_i = self.bm25_meta[i] if i < len(self.bm25_meta) else {}
            src_i = meta_i.get("source", "unknown")
            if cid not in novos_ids and src_i not in fontes_lote:
                kept.append(i)
        antigos_sem_novos = [
            (self.bm25_corpus[i], self.bm25_roles[i], self.bm25_meta[i], self.bm25_ids[i])
            for i in kept
        ]
        novos_tuplas = [
            (docs[j], set(metadatas[j]["allowed_roles"]), metadatas[j], ids[j])
            for j in range(len(ids))
        ]
        self.bm25_corpus = [c[0] for c in antigos_sem_novos] + [t[0] for t in novos_tuplas]
        self.bm25_roles = [c[1] for c in antigos_sem_novos] + [t[1] for t in novos_tuplas]
        self.bm25_meta = [c[2] for c in antigos_sem_novos] + [t[2] for t in novos_tuplas]
        self.bm25_ids = [c[3] for c in antigos_sem_novos] + [t[3] for t in novos_tuplas]
        # Re-embede corpus atualizado (denso real acompanha o corpus)
        self.dense_embeddings = self._embed_texts(self.bm25_corpus) if self.bm25_corpus else []
        self.bm25 = BM25Okapi([d.split() for d in self.bm25_corpus]) if self.bm25_corpus else None

    # ---------- scores ----------

    def _dense_scores(self, query: str, n_candidates: int) -> dict:
        """Busca densa com embeddings semânticos reais.
        Retorna {chunk_id: score cosseno 0..1} alinhado com bm25_corpus."""
        if not self.bm25_corpus:
            return {}
        try:
            q_emb = self._embed_texts([query])[0]
        except Exception:
            return {}
        out = {}
        for cid, emb in zip(self.bm25_ids, self.dense_embeddings):
            if cid in out:
                continue
            out[cid] = _cosine(q_emb, emb)
        return out

    def _bm25_scores(self, query: str) -> list:
        """Scores BM25 normalizados para 0..1 por chunk (índice posicional).
        Normalização por máximo: chunk com score positivo NUNCA zera
        (Etapa 4R: min-max zerava candidato relevante igual ao mínimo)."""
        if not self.bm25:
            return []
        raw = self.bm25.get_scores(query.split())
        if len(raw) == 0:
            return []
        mx = max(raw)
        if mx <= 0:
            return [0.0] * len(raw)
        return [s / mx for s in raw]

    # ---------- busca ----------

    def retrieve(self, query: str, k: int = 4, user_role: str = None) -> list:
        # Padrão NEGAR (Etapa 2): sem user_role, nenhuma busca
        if user_role is None:
            return []

        # Expansão de candidatos: busca mais que k para ACL não passar fome
        n_candidates = max(k * CANDIDATE_EXPANSION, k + 5)

        dense = self._dense_scores(query, n_candidates)
        bm25 = self._bm25_scores(query)

        w_dense, w_sparse = self.weights
        candidates = []
        for i, content in enumerate(self.bm25_corpus):
            roles = self.bm25_roles[i] if i < len(self.bm25_roles) else set()
            # ACL aplicada por candidato (não no top-k): viewer pula chunks admin
            if user_role not in roles:
                continue
            cid = self._chunk_id_by_idx(i)
            candidates.append({
                "chunk_id": cid,
                "content": content,
                "dense_score": dense.get(cid, 0.0),
                "bm25_score": bm25[i] if i < len(bm25) else 0.0,
                "source": self.bm25_meta[i]["source"] if i < len(self.bm25_meta) else "unknown",
                "page_number": self.bm25_meta[i]["page_number"] if i < len(self.bm25_meta) else 0,
                # Persistido antigo sem classe: mais restritiva (8R).
                "data_class": (self.bm25_meta[i].get("data_class") if i < len(self.bm25_meta) else None) or "sensivel",
                # Papéis do chunk expostos para a re-checagem de ACL no
                # /query (defesa em profundidade, issue #24).
                "allowed_roles": sorted(roles),
            })

        if not candidates:
            return []

        # Fusão: score final = pesos declarados sobre scores normalizados.
        # Sem o sinal denso (dependência opcional ausente), renormaliza
        # para BM25 puro em vez de teto artificial de w_sparse.
        for c in candidates:
            if self.dense_available and dense:
                c["score"] = w_dense * c["dense_score"] + w_sparse * c["bm25_score"]
            else:
                c["score"] = c["bm25_score"]

        candidates.sort(key=lambda c: c["score"], reverse=True)
        return candidates[:k]

    def _chunk_id_by_idx(self, idx: int) -> str:
        """Recupera o chunk_id estável a partir do índice posicional."""
        return self.bm25_ids[idx] if idx < len(self.bm25_ids) else str(idx)
