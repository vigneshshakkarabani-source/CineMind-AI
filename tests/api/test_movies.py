def test_search(client):
    assert client.get("/movies/search?q=matrix").json()["movies"][0]["movieId"]==2571
    assert client.get("/movies/search?q=interstelar").json()["movies"][0]["movieId"]==109487
    row = client.get("/movies/1").json()
    history = client.app.state.service.manager.engine.pop.seen
    assert row["year"]==1995 and row["training_count"]==sum(1 in ids for ids in history.values())
    assert client.get("/movies/9999999").status_code==404
    assert client.get("/movies/search?limit=1000").status_code==422
    assert "Action" in client.get("/genres").json()


def test_missing_fields(client):
    movie = next(i for i,m in client.app.state.service.catalog.movies.items() if m["year"] is None)
    assert client.get(f"/movies/{movie}").json()["year"] is None
