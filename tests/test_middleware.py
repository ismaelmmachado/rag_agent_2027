# Ref: OBSERVABILITY.md / RF-10
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_middleware_injects_request_id():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert "X-Request-ID" in resp.headers
    assert resp.headers["X-Request-ID"]

def test_middleware_request_id_uuid4():
    resp = client.get("/health")
    rid = resp.headers["X-Request-ID"]
    import uuid
    uuid.UUID(rid)  # válida UUID
