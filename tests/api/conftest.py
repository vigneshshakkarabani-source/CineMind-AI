import pytest
from fastapi.testclient import TestClient
from backend.main import create_app


@pytest.fixture(scope="session")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("LLM_PROVIDER","rule_based")
        with TestClient(create_app()) as http:
            yield http


@pytest.fixture
def sid(client):
    return client.post("/session",json={}).json()["session_id"]
