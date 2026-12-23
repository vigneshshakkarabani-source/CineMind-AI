from fastapi.testclient import TestClient
from backend.main import create_app


def test_health(client):
    response = client.get("/health")
    assert response.status_code==200 and response.headers["X-Request-ID"]
    info = response.json()
    assert info["model_ready"] and info["catalog_ready"] and info["offline_fallback"]
    assert info["conversation_provider"]=="rule_based" and info["active_model"]=="popularity"
    assert client.get("/docs").is_success and client.get("/redoc").is_success
    assert "/feedback" in client.get("/openapi.json").json()["paths"]


def test_unavailable(monkeypatch):
    def fail():
        raise FileNotFoundError("hidden")
    monkeypatch.setattr("backend.main.ConversationManager",fail)
    with TestClient(create_app()) as http:
        assert http.get("/health").status_code==503
        assert http.get("/genres").status_code==503
