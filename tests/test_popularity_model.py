import pandas as pd
from src.models.popularity import PopularityRecommender


def test_full_order_and_exclusions(tmp_path):
    movies = pd.DataFrame(dict(movieId=[4,3,2,1], title=list("DCBA"), genres=["X"]*4))
    train = pd.DataFrame(dict(userId=[1,2,2,3,1],movieId=[3,3,2,1,4],rating=[4,5,4,5,2]))
    model = PopularityRecommender().fit(train,movies)
    top = model.get_popular_movies()
    assert top.movieId.tolist() == [3,1,2,4]
    assert top.score.tolist() == [2,1,1,0]
    assert top.movieId.is_unique
    assert model.recommend(1).movieId.tolist() == [1,2]
    pd.testing.assert_frame_equal(model.recommend(999),top)
    path = tmp_path/"model.pkl"
    model.save_model(path)
    pd.testing.assert_frame_equal(model.recommend(1), model.load_model(path).recommend(1))
