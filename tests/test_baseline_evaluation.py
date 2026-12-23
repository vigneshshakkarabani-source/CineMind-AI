import pandas as pd
from src.models.popularity import PopularityRecommender
from src.evaluation.evaluate_baseline import evaluate_model


def test_eligibility():
    train = pd.DataFrame([(u,i,4) for u,n in [(1,5),(2,4),(3,5)] for i in range(n)],
                         columns=["userId","movieId","rating"])
    movies = pd.DataFrame(dict(movieId=range(6),title=list("ABCDEF"),genres=["X"]*6))
    val = pd.DataFrame(dict(userId=[1,2,3], movieId=[5]*3, rating=[4,5,3.5]))
    model = PopularityRecommender().fit(train,movies)
    scores, users = evaluate_model(model,train,val,6)
    assert users.userId.tolist()==[1]
    assert scores["ndcg_at_10"]==1 and scores["precision_at_10"]==.1
    assert model.ranking.score.sum()==len(train)
    assert model.ranking.set_index("movieId").score[5]==0


def test_independent_validation_replay():
    """Rebuild rankings from counters and verify each eligible user's scores."""
    from collections import Counter, defaultdict
    from math import log2
    import pytest
    from src.loading import load_tables
    from src.data_split import chronological_split

    tables = load_tables()
    train, val, _ = chronological_split(tables["ratings"])
    movies = tables["movies"]
    model = PopularityRecommender().fit(train, movies)
    scores, per_user = evaluate_model(model, train, val, len(movies))
    votes = Counter()
    seen, liked = defaultdict(set), defaultdict(set)
    for row in train.itertuples():
        seen[row.userId].add(row.movieId)
        if row.rating >= 4:
            votes[row.movieId] += 1
    for row in val.itertuples():
        if row.rating >= 4 and len(seen[row.userId]) >= 5:
            liked[row.userId].add(row.movieId)
    assert set(per_user.userId) == set(liked)
    order = sorted(movies.movieId, key=lambda i: (-votes[i], i))
    assert model.ranking.movieId.tolist() == order
    exposed = set()
    for row in per_user.itertuples():
        truth = liked[row.userId]
        top = [i for i in order if i not in seen[row.userId]][:10]
        exposed.update(top)
        hits = [rank for rank, i in enumerate(top, 1) if i in truth]
        ideal = sum(1/log2(j+1) for j in range(1, min(10,len(truth))+1))
        assert row.precision_at_10 == len(hits)/10
        assert row.recall_at_10 == len(hits)/len(truth)
        assert row.ndcg_at_10 == pytest.approx(sum(1/log2(j+1) for j in hits)/ideal)
    assert scores["catalog_coverage"] == len(exposed)/len(movies)
