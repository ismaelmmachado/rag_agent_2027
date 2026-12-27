# Issue #22 — painel de auditoria por resposta.
# Registro em memória por request_id com os valores reais da requisição.
# Sem conteúdo de chunk e sem pergunta crua: só metadados auditáveis.
# Persistência externa/retenção estão fora de escopo (issue #22).
import threading

_store: dict = {}
_lock = threading.Lock()
_MAX_REGISTROS = 1000


def record_audit(registro: dict) -> None:
    """Guarda o registro de auditoria da requisição (cópia defensiva)."""
    with _lock:
        _store[registro["request_id"]] = dict(registro)
        # Teto simples: descarta os mais antigos (ordem de inserção).
        while len(_store) > _MAX_REGISTROS:
            _store.pop(next(iter(_store)))


def get_audit(request_id: str):
    with _lock:
        registro = _store.get(request_id)
        return dict(registro) if registro is not None else None
