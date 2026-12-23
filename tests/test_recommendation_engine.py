import pytest


def test_catalog(engine):
    for key,rows in engine.compare_models(1,2).items():
        assert len(rows)==2 and len({r["movieId"] for r in rows})==2
        assert rows==engine.recommend(1,2,key)
        for r in rows:
            assert r["movieId"] in {60,70,80,90}
            assert set(r)==set("rank movieId title genres score model evidence explanation".split())
    assert engine.recommend(1,exclude_ids=[60,70,80,90])==[]
    assert engine.recommend(1,top_k=0)==[]
    assert engine.recommend(1,exclude_ids=[60,70,80])[0]["movieId"]==90
    assert engine.recommend(1)[0]["model"]=="collaborative"
    assert engine.recommend(999)[0]["model"]=="popularity"
    assert engine.search_movies("a")[0]["movieId"]==10
    with pytest.raises(ValueError):
        engine.recommend(1,model="invalid")
