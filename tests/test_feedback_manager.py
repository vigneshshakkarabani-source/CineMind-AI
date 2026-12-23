import pytest


@pytest.mark.parametrize("action,field",[("LIKE","liked"),("DISLIKE","disliked"),("SKIP","skipped"),("SEEN","seen")])
def test_idempotent(assistant,action,field):
    sid = assistant.start_session()
    for _ in range(2):
        result = assistant.submit_feedback(sid,1,action)
        assert 1 not in [r.movieId for r in result.recommendations]
    assert result.active_preferences[field+"_movie_ids"]==[1]
    if action in ("SKIP","SEEN"):
        assert not result.active_preferences["liked_movie_ids"] and not result.active_preferences["disliked_movie_ids"]
    assert not assistant.submit_feedback(sid,1,action,undo=True).active_preferences[field+"_movie_ids"]


def test_dislike_penalty(assistant):
    s = assistant.start_session()
    before = assistant.recommend(s)
    movie = before.recommendations[0].movieId
    after = assistant.chat(s,"/dislike 1")
    assert after.active_preferences["disliked_movie_ids"]==[movie]
    assert any(r.evidence["penalty"]>0 for r in after.recommendations)
    for item in after.recommendations:
        e = item.evidence
        assert item.score==pytest.approx(e["base_normalized_score"]-.2*e["similarity_to_disliked"])
    assert assistant.sessions.get_session(s).debug_changes["before"][0]==movie
    assert not assistant.submit_feedback(s,movie,"LIKE").active_preferences["disliked_movie_ids"]
