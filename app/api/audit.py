# Issue #22 — painel de auditoria por resposta.
# GET /audit/{request_id} com token no header X-User-Token.
# Fronteira de papel: só o papel que fez a requisição (ou admin) lê a
# auditoria dela — viewer nunca vê chunk/metadado de requisição admin.
from typing import Optional

from fastapi import APIRouter, Header, HTTPException

from app.core.security import InvalidToken, resolve_identity
from app.observability.audit import get_audit

router = APIRouter()


@router.get("/audit/{request_id}")
async def audit(request_id: str, x_user_token: Optional[str] = Header(None)):
    try:
        identity = resolve_identity(x_user_token or "")
    except InvalidToken:
        raise HTTPException(status_code=401, detail="Token inválido ou ausente")
    registro = get_audit(request_id)
    if registro is None:
        raise HTTPException(status_code=404, detail="Auditoria não encontrada")
    if registro["role"] != identity["role"] and identity["role"] != "admin":
        raise HTTPException(
            status_code=403, detail="Auditoria fora do papel do solicitante"
        )
    return registro
