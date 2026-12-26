# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 2
# Ref: SECURITY_GOVERNANCE.md / Seção 1
import os
import pytest
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")


def _set_tokens(monkeypatch, value):
    monkeypatch.setenv("APP_TOKENS", value)


class TestResolveIdentity:
    def test_token_valido_retorna_papel_real(self, monkeypatch):
        _set_tokens(monkeypatch, "tok_admin:admin,tok_view:viewer")
        from app.core.security import resolve_identity
        identity = resolve_identity("tok_admin")
        assert identity["role"] == "admin"
        identity_v = resolve_identity("tok_view")
        assert identity_v["role"] == "viewer"

    def test_token_vazio_negado(self, monkeypatch):
        _set_tokens(monkeypatch, "tok_admin:admin")
        from app.core.security import resolve_identity, InvalidToken
        with pytest.raises(InvalidToken):
            resolve_identity("")

    def test_token_lixo_negado(self, monkeypatch):
        _set_tokens(monkeypatch, "tok_admin:admin")
        from app.core.security import resolve_identity, InvalidToken
        with pytest.raises(InvalidToken):
            resolve_identity("token-inexistente-xyz")

    def test_sem_config_negado(self, monkeypatch):
        monkeypatch.delenv("APP_TOKENS", raising=False)
        from app.core.security import resolve_identity, InvalidToken
        with pytest.raises(InvalidToken):
            resolve_identity("qualquer-coisa")  # padrão negar: sem fonte, nega


class TestRetrievePadraoNegar:
    def test_retrieve_sem_role_negado(self):
        # user_role=None deve retornar vazio (nunca sem filtro)
        from app.retrieval.hybrid import HybridRetriever
        chunks = [
            {"content": "documento publico de teste", "context_political": {"allowed_roles": ["viewer"]}},
        ]
        retriever = HybridRetriever()
        retriever.index_documents(chunks)
        assert retriever.retrieve("documento", k=4, user_role=None) == []
