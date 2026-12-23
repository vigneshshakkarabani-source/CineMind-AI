import pytest


@pytest.mark.parametrize("action,key",[("like","liked"),("skip","skipped"),("seen","seen"),("dislike","disliked")])
def test_actions(client,sid,action,key):
    body = dict(session_id=sid,action=action,movie_id=1)
    for _ in range(2):
        r = client.post("/feedback",json=body).json()
        assert r["active_preferences"][key+"_movie_ids"]==[1]
        assert 1 not in r["last_recommendation_ids"]
    body["undo"] = True
    assert not client.post("/feedback",json=body).json()["active_preferences"][key+"_movie_ids"]


def test_why(client,sid):
    row = client.post("/recommend",json={"session_id":sid}).json()["recommendations"][0]
    result = client.post("/feedback",json=dict(session_id=sid,action="why",movie_id=row["movieId"])).json()
    assert row["explanation"] in result["message"] and not result["recommendations"]
    assert client.post("/feedback",json=dict(session_id=sid,action="like",movie_id=9999999)).status_code==404
