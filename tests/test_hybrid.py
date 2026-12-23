import numpy as np
import pytest
from src.models.hybrid import HybridRecommender


def test_ranks(sample):
    h = sample[-1]["hybrid"]
    np.testing.assert_allclose(h.normalize_scores([4,4,8]),[.5,.5,1])
    np.testing.assert_allclose(h.calculate_hybrid_scores([1,2],[2,1]),[.75,.75])
    with pytest.raises(ValueError):
        HybridRecommender(1.2)
    with pytest.raises(ValueError):
        h.calculate_hybrid_scores([1],[1,2])


def test_endpoints(sample):
    models = sample[-1]
    h = models["hybrid"]
    for a,key in [(0,"content"),(1,"collaborative")]:
        h.alpha = a
        assert h.recommend(1,exclude_ids=[60]).movieId.tolist()==models[key].recommend(1,exclude_ids=[60]).movieId.tolist()
    assert h.recommend_for_new_user(preferred_genres=["C"]).movieId.iloc[0]==50
    assert h.recommend(999).movieId.tolist()==models["popularity"].recommend(None).movieId.tolist()
