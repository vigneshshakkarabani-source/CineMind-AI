from datetime import timedelta


def test_isolation(client,sid):
    b = client.post("/session",json={"user_id":1}).json()
    assert b["profile"]["total_ratings"]>0
    client.post("/chat",json=dict(session_id=sid,message="Only action"))
    before = client.get("/session/"+sid).json()
    assert before["active_filters"]["required_genres"]==["Action"]
    result = client.post("/reset",json={"session_id":b["session_id"]}).json()
    assert not result["active_filters"] and result["profile"]==b["profile"]
    assert client.get("/session/"+sid).json()==before
    assert client.post("/session",json={"user_id":100000}).status_code==404


def test_expired(client,sid):
    client.app.state.service.manager.sessions.sessions[sid].updated_at-=timedelta(days=2)
    assert client.get("/session/"+sid).status_code==404
    assert client.get("/session/nope").status_code==404
