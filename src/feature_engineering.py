"""Catalog features and partition-local aggregates."""
import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer
from .preprocessing import prepare_events


def movie_features(movies: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Keep catalog titles intact and encode only named genres."""
    m = movies.copy()
    pattern = r"\s*\((\d{4})\)\s*$"
    m["release_year"] = m.title.str.extract(pattern, expand=False).astype("Int64")
    m["missing_year"] = m.release_year.isna()
    m["clean_title"] = m.title.str.replace(pattern, "", regex=True).str.strip()
    labels = m.genres.replace("(no genres listed)", "").map(lambda x: x.split("|") if x else [])
    encoder = MultiLabelBinarizer()
    matrix = encoder.fit_transform(labels)
    m["genre_count"] = matrix.sum(axis=1)
    return m, pd.DataFrame(matrix, index=m.movieId, columns=encoder.classes_).reset_index()


def rating_features(ratings: pd.DataFrame) -> pd.DataFrame:
    """Derive event-local fields without imputing missing feedback."""
    r = prepare_events(ratings)
    return r.assign(year=r.event_time.dt.year, month=r.event_time.dt.month,
                    positive=r.rating.astype("Float64").ge(4))


def training_stats(train: pd.DataFrame, movies: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Count each named genre on positive training events, retaining ties."""
    events = train.assign(positive=train.rating.ge(4))
    stats = events.groupby("movieId").agg(rating_count=("rating", "size"),
        mean_rating=("rating", "mean"), rating_std=("rating", "std"),
        positive_count=("positive", "sum")).reindex(movies.movieId)
    for col in ["rating_count", "positive_count"]:
        stats[col] = stats[col].fillna(0).astype(int)
    users = events.groupby("userId").agg(total_ratings=("rating", "size"),
        mean_rating=("rating", "mean"), positive_count=("positive", "sum"))
    liked = events[events.positive].merge(movies[["movieId", "genres"]], on="movieId")
    genres = liked.set_index("userId").genres.str.split("|").explode()
    users["favorite_genres"] = genres[genres != "(no genres listed)"].groupby(level=0).agg(
        lambda s: "|".join(s.mode()))
    return stats.reset_index(), users.reset_index()
