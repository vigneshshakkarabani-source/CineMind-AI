import numpy as np
import pytest
from src.models.collaborative import CollaborativeFilteringRecommender as CF


def test_dimensions_predictions(sample):
    t,m,models = sample
    c = models["collaborative"]
    assert c.user_factors.shape==(2,3) and c.movie_factors.shape==(8,3)
    assert c.user_mapping=={1:0,2:1} and c.movie_mapping[80]==7
    assert c.global_mean==t.rating.mean()
    assert c.user_bias[0]<0 and c.movie_bias[0]>0
    assert c.predict_rating(1,10)==pytest.approx(t.rating.mean()+c.user_bias[0]+c.movie_bias[0]+
                                                 c.user_factors[0]@c.movie_factors[0])
    assert c.history[-1]["training_loss"]<c.history[0]["training_loss"]
    assert c.predict_rating(1,999)==.5
    assert np.isfinite(c.score_candidates(1)).all()
    assert c.recommend(999).movieId.tolist()==models["popularity"].recommend(999).movieId.tolist()
    assert 10 not in c.get_similar_movies(10)


def test_checkpoint_and_seed(sample):
    t,m,_ = sample
    scores = iter([1,0,0,0])
    c = CF(maximum_epochs=10,evaluation_interval=1).fit(t,m,checkpoint=lambda _:dict(ndcg_at_10=next(scores)))
    expected = CF(maximum_epochs=1).fit(t,m)
    assert len(c.history)==4 and c.best_epoch==1
    for name in c.arrays:
        np.testing.assert_array_equal(getattr(c,name),getattr(expected,name))
