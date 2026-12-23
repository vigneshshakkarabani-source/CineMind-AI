import pytest


@pytest.mark.parametrize("model",["auto","content","popularity","collaborative","hybrid"])
def test_eligible(client,model):
    sid = client.post("/session",json={"user_id":1}).json()["session_id"]
    body = dict(session_id=sid,model=model,top_k=7,required_genres=["Action"],
                excluded_genres=["Horror"],minimum_year=2010,maximum_year=2017)
    response = client.post("/recommend",json=body)
    assert response.status_code==200
    data = response.json()
    assert data["count"]==7 and data["processing_ms"]>0
    assert data["model_used"]==("popularity" if model=="auto" else model)
    for i,r in enumerate(data["recommendations"],1):
        assert r["rank"]==i and 2010<=r["year"]<=2017
        assert "Action" in r["genres"] and "Horror" not in r["genres"]
        assert r["movieId"] not in client.app.state.service.manager.engine.pop.seen[1]
        assert r["explanation"]


def test_empty(client,sid):
    assert client.post("/recommend",json=dict(session_id=sid,minimum_year=2050)).json()["count"]==0
    assert client.post("/recommend",json=dict(session_id=sid,maximum_year=1990)).status_code==409
    assert client.get("/session/"+sid).json()["active_filters"]=={"minimum_year":2050}


def test_fallback(client,sid):
    body = dict(session_id=sid,model="collaborative")
    r = client.post("/recommend",json=body).json()
    assert r["model_used"]=="popularity" and r["warnings"]
