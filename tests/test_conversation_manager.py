from src.evaluation.evaluate_conversations import DEMO, violations


def test_demo_isolation(assistant):
    a,b = assistant.start_session(),assistant.start_session(1)
    assistant.chat(b,"Only Action")
    frozen = assistant.sessions.get_session(b)
    for n,msg in enumerate(DEMO,1):
        before = assistant.sessions.get_session(a)
        r = assistant.chat(a,msg)
        current = assistant.sessions.get_session(a)
        assert not violations(assistant,current,r.recommendations)
        if n not in (5,8):
            assert r.recommendations
        if n==4:
            assert before.last_recommendation_ids[0] in current.seen_movie_ids
        if n==5:
            assert r.needs_clarification and current.last_recommendation_ids==before.last_recommendation_ids
        if n==7:
            assert not set(before.displayed).intersection(current.last_recommendation_ids)
    assert not current.seed_movie_ids and not current.conversation_history
    assert assistant.sessions.get_session(b)==frozen


def test_stored_explanation_and_rollback(assistant,monkeypatch):
    sid = assistant.start_session()
    rows = assistant.chat(sid,"I like Shutter Island").recommendations
    assert rows[0].evidence["source_movie_id"]==74458
    def fail(*args):
        raise RuntimeError("fixture")
    monkeypatch.setattr(assistant.ranker,"rank",fail)
    assert rows[1].explanation in assistant.chat(sid,"Why did you recommend number 2?").message
    before = assistant.sessions.get_session(sid)
    assert assistant.chat(sid,"Only Horror").warnings
    assert assistant.sessions.get_session(sid)==before


def test_clarification_and_limits(assistant):
    sid = assistant.start_session()
    assert assistant.chat(sid,"Why this one?").needs_clarification
    assert len(assistant.recommend(sid,3).recommendations)==3
    r = assistant.chat(sid,"I already watched it")
    assert r.needs_clarification
    row = assistant.sessions.get_session(sid).last_recommendation_ids[1]
    assert assistant.chat(sid,"2").active_preferences["seen_movie_ids"]==[row]


def test_corrections(assistant):
    sid = assistant.start_session()
    assistant.chat(sid,"Only Action after 2010")
    assistant.chat(sid,"No Horror")
    r = assistant.chat(sid,"Remove the horror filter")
    assert "excluded_genres" not in r.active_filters
    assert r.active_filters["minimum_year"]==2011 and r.active_filters["required_genres"]==["Action"]
    assistant.chat(sid,"I like Inception")
    assert not assistant.chat(sid,"Clear preferences").active_preferences["liked_movie_ids"]
    assistant.chat(sid,"I like King Kong")
    assert assistant.chat(sid,"2005").active_preferences["liked_movie_ids"]==[41569]


def test_context_reversal(assistant):
    sid = assistant.start_session()
    assistant.chat(sid,"I dislike Inception")
    assert assistant.get_preferences(sid)["disliked_movie_ids"]==[79132]
    assert not assistant.chat(sid,"Undo dislike Inception").active_preferences["disliked_movie_ids"]
    assistant.chat(sid,"I like Interstelar")
    assert assistant.chat(sid,"the first one").active_preferences["liked_movie_ids"]==[109487]
