from unittest.mock import Mock
import httpx
import pytest
from src.llm.ollama_provider import OllamaProvider
from src.utils.config import Settings


def test_followup(client,sid):
    for msg in ["I liked Shutter Island","Action movies","After 2010"]:
        r = client.post("/chat",json=dict(session_id=sid,message=msg,top_k=4)).json()
        assert len(r["recommendations"])==4
    assert r["active_preferences"]["liked_movie_ids"]==[74458]
    assert r["active_filters"]["minimum_year"]==2011
    assert all("Action" in m["genres"] for m in r["recommendations"])


@pytest.mark.parametrize("raw",[httpx.ReadTimeout("hidden"),"bad json"])
def test_provider_failure(client,sid,raw,monkeypatch):
    provider = OllamaProvider(Settings(ollama_model="mock",llm_max_retries=0))
    provider.request = Mock(side_effect=raw) if isinstance(raw,Exception) else Mock(return_value=raw)
    monkeypatch.setattr(client.app.state.service.manager.parser,"provider",provider)
    before = client.get("/session/"+sid).json()
    r = client.post("/chat",json=dict(session_id=sid,message="Cozy evening please")).json()
    assert r["warnings"] and r["provider_used"]=="rule_based"
    assert client.get("/session/"+sid).json()==before


def test_rollback(client,sid,monkeypatch):
    monkeypatch.setattr(client.app.state.service.manager.ranker,"rank",Mock(side_effect=RuntimeError("private")))
    r = client.post("/chat",json=dict(session_id=sid,message="No horror"))
    assert r.status_code==503 and "private" not in r.text
    assert not client.get("/session/"+sid).json()["active_filters"]
