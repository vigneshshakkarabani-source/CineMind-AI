import numpy as np


def test_profiles(sample):
    c = sample[-1]["content"]
    np.testing.assert_equal(c.get_movie_features(20),[1,1,0])
    np.testing.assert_equal(c.get_movie_features(40),[0,0,0])
    np.testing.assert_equal(c.build_user_profile(1),[1,.5,0])
    np.testing.assert_allclose(c.score_candidates(None,[10,20,90],favorite_movie_ids=[20]),
                               [2**-.5,1,0])
    assert c.recommend_similar_movies(20).movieId.iloc[0]==80
    assert 20 not in c.recommend_similar_movies(20).movieId.values
    assert c.recommend(None,preferred_genres=["c"]).movieId.iloc[0]==50
    assert c.recommend(None,favorite_movie_ids=[90]).evidence.iloc[0]["fallback"]
