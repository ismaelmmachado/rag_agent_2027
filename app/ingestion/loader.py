# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 5
# Ref: DATA_MODEL.md / RF-01
import os
import re
from datetime import date
from pypdf import PdfReader

from app.core.data_class import validar_data_class

# Heurísticas de chunking estrutural (Etapa 5):
# - Linha iniciando artigo/parágrafo abre novo bloco (Art., §, Parágrafo, CAPÍTULO)
# - Linhas "tabulares" (2+ células separadas por 2+ espaços) contíguas formam
#   um bloco único (tabela preservada, célula curta não descartada)
# - Prosaw normal fecha bloco em linha vazia

_INICIO_BLOCO = re.compile(r"^(Art\.|§|Paragrafo|Parágrafo|CAP[IÍ]TULO|Par\.|cap\.|art\.)", re.IGNORECASE)
_LINHA_TABULAR = re.compile(r"\S+\s{2,}\S+")


def structural_blocks(text: str) -> list[str]:
    """Divide o texto da página em blocos estruturais (títulos, artigos, tabelas)."""
    lines = text.split("\n")
    blocks: list[str] = []
    current: list[str] = []
    current_is_table = False

    def flush():
        nonlocal current, current_is_table
        if current:
            blocks.append("\n".join(current).strip())
        current = []
        current_is_table = False

    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        is_table_line = bool(_LINHA_TABULAR.search(stripped)) and not _INICIO_BLOCO.match(stripped)
        abre_bloco = bool(_INICIO_BLOCO.match(stripped))

        if abre_bloco and current:
            # Novo artigo/parágrafo: fecha o anterior
            flush()
        elif is_table_line != current_is_table and current:
            # Transição prosa <-> tabela: fecha bloco anterior
            flush()

        current.append(stripped)
        current_is_table = is_table_line

    flush()
    # Descarta apenas blocos de ruído puro (< 3 chars), nunca células com conteúdo
    return [b for b in blocks if len(b) >= 3]


def _freshness(doc_date: str) -> float:
    """Freshness calculada da data do documento (1.0 hoje → 0.0 em ~10 anos)."""
    d = date.fromisoformat(doc_date)
    dias = (date.today() - d).days
    # Clamp 0..1: data futura não gera freshness > 1 (confiança inventada)
    return min(1.0, max(0.0, 1.0 - dias / 3650))


def ingest_document(
    path: str,
    allowed_roles: list[str] | None,
    source: str | None = None,
    doc_date: str | None = None,
    data_class: str | None = None,
) -> list[dict]:
    """Ingestão governável de um documento PDF.

    - allowed_roles é EXPLÍCITO por documento (metadado de ingestão).
      Sem papéis definidos: rejeita (quarentena) — nunca nasce público.
    - data_class é a classe de sensibilidade (publica|interna|sensivel),
      distinta de allowed_roles. Sem declaração: assume a mais
      restritiva (sensivel), nunca a mais permissiva (Etapa 8R).
    - Nada nasce is_verified=True: verificação é revisão humana.
    - freshness calculada de doc_date; sem data, campo não é inventado.
    - Chunking por estrutura: artigos e tabelas preservados, citáveis.
    """
    if not allowed_roles:
        raise ValueError("Documento sem papéis definidos (allowed_roles) — vai para quarentena")
    classe = validar_data_class(data_class)

    if not os.path.exists(path):
        raise FileNotFoundError(f"PDF não encontrado: {path}")

    reader = PdfReader(path)
    source = source or os.path.basename(path)

    chunks: list[dict] = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if not text.strip():
            continue
        for bloco in structural_blocks(text):
            chunk = {
                "content": bloco,
                "source": source,
                "page_number": i + 1,
                # Classe de sensibilidade vive no contexto político,
                # ao lado de allowed_roles mas distinta dele (8R).
                "context_political": {"allowed_roles": list(allowed_roles), "data_class": classe},
                "context_operational": {"is_verified": False},
            }
            if doc_date:
                chunk["context_temporal"] = {"doc_date": doc_date, "freshness_score": _freshness(doc_date)}
            else:
                chunk["context_temporal"] = {"doc_date": None}
            chunks.append(chunk)
    return chunks


# Compatibilidade: código antigo chamava load_pdf — mantém assinatura com
# papéis explícitos obrigatórios (sem default público)
def load_pdf(path: str, allowed_roles: list[str] | None = None, source: str | None = None, doc_date: str | None = None, data_class: str | None = None) -> list[dict]:
    return ingest_document(path, allowed_roles, source=source, doc_date=doc_date, data_class=data_class)
