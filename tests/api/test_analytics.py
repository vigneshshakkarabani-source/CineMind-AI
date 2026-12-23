from src.utils.model_utils import REPORT,read


def test_snapshot(client):
    assert len(client.get("/models").json()["available"])==4
    r = client.get("/analytics")
    assert "session_id" not in r.text
    assert r.json()["validation"]==read(REPORT/"model_comparison.json")
    assert r.json()["dataset"]["ratings"]==100836
    expected = 91061 if client.app.state.service.manager.engine.final else 81493
    assert sum(r.json()["training"]["distribution"].values())==expected
