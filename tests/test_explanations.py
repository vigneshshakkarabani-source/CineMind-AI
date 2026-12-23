def test_grounded(engine,sample):
    row = engine.recommend(1,model="content")[0]
    e = row["evidence"]
    assert set(e["shared_genres"])<=set(row["genres"])
    assert e["source_movie_ids"] and set(e["source_movie_ids"])<={10,20}
    assert row["movieId"]==80 and e["positive_count"]==0
    train = sample[0]
    for item in engine.recommend(1,model="content"):
        assert item["evidence"]["positive_count"]==len(train[(train.movieId==item["movieId"]) & (train.rating>=4)])
    new = engine.recommend_for_new_user([10,20,30],["C"])
    assert all(x["movieId"] not in [10,20,30] for x in new)
    assert all(set(x["evidence"]["matching_preferences"])<=set(x["genres"]) for x in new)
    assert "1 training" in engine.recommend(None)[0]["explanation"]
