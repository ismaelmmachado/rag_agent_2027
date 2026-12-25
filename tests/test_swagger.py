# Ref: PRODUCT.md Seção 5, Critério 6 (Swagger/OpenAPI funcional)
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_openapi_docs_available():
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    paths = resp.json()["paths"]
    assert "/query" in paths
    assert "/health" in paths
    assert "/metrics" in paths

def test_swagger_ui_renders():
    resp = client.get("/docs")
    assert resp.status_code == 200
    assert "swagger" in resp.text.lower() or "fastapi" in resp.text.lower()
