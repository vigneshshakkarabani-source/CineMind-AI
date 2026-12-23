import pandas as pd
from src.feature_engineering import movie_features, rating_features, training_stats


def test_catalog():
    raw = pd.DataFrame(dict(movieId=[1,2], title=["A (1980) (2020) ", "B (TV)"],
                            genres=["Drama|Action","(no genres listed)"]))
    movies, codes = movie_features(raw)
    assert movies.title.equals(raw.title)
    assert movies.clean_title.tolist() == ["A (1980)", "B (TV)"]
    assert movies.release_year[0] == 2020 and pd.isna(movies.release_year[1])
    assert movies.missing_year.tolist() == [False, True]
    assert movies.genre_count.tolist() == [2,0]
    assert codes.values.tolist() == [[1,1,1],[2,0,0]]


def test_threshold_and_training_stats():
    events = rating_features(pd.DataFrame(dict(timestamp=[1,2], userId=[1,1],
                                               movieId=[1,2], rating=[3.5,4])))
    assert events.positive.tolist() == [False, True]
    assert (events.year[0],events.month[0]) == (1970,1)
    m, u = training_stats(events,pd.DataFrame(dict(movieId=[1,2,3], genres=["A","B|C","D"])))
    assert u.favorite_genres.item() == "B|C"
    assert m.rating_count.tolist() == [1,1,0] and pd.isna(m.mean_rating[2])
