import pytest


@pytest.mark.parametrize("data",[{"top_k":0},{"top_k":21},{"top_k":"1"},{"required_genres":["xyz"]},
                                  {"minimum_year":0},{"model":"xyz"}])
def test_limits(client,sid,data):
    r = client.post("/recommend",json=dict(session_id=sid,**data))
    assert r.status_code==422 and not r.json()["success"]
    assert r.json()["request_id"]==r.headers["X-Request-ID"]


def test_invalid_chat(client,sid):
    for msg in ["  ","x"*1201]:
        assert client.post("/chat",json=dict(session_id=sid,message=msg)).status_code==422
    assert client.post("/chat",content="{").status_code==422
    assert client.post("/chat",json=dict(session_id="0"*32,message="Hey")).status_code==404
