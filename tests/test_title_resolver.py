def test_matching(assistant):
    t = assistant.titles
    for name,i in [("the MATRIX",2571),("Shutter Island (2010)",74458),("Toy Story",1),
                  ("Matrix, The (1999)",2571),("Shutter-Island",74458)]:
        assert t.resolve_title(name)[0]==i
    assert 2571 in t.search_movies("matri")
    assert t.resolve_title("Interstelar")[0] is None
    assert 109487 in t.resolve_title("Interstelar")[1]
    assert t.resolve_title("King Kong")[0] is None
    assert t.resolve_title("zzzzzzzzzzzzz")[0] is None
    assert t.get_movie_by_id(99999999) is None


def test_pending(assistant):
    sid = assistant.start_session()
    r = assistant.chat(sid,"I like King Kong")
    assert r.needs_clarification and len(r.clarification_options)>1
    assert assistant.chat(sid,"99").needs_clarification
    assert not assistant.get_preferences(sid)["liked_movie_ids"]
    r = assistant.chat(sid,"1")
    assert r.active_preferences["liked_movie_ids"]==[2366]
    assert 2366 not in [i.movieId for i in r.recommendations]
