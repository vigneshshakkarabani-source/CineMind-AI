import pandas as pd
import pytest

from src.audit import audit
from src.loading import load_tables
from src.preprocessing import prepare_events


@pytest.fixture(scope="module")
def tables():
    return load_tables()


def test_snapshot(tables):
    passed, report = audit(tables)
    assert passed, report


def test_links(tables):
    links = tables["links"]
    assert links.loc[links.movieId == 1, "imdbId"].item() == "0114709"
    assert links.tmdbId.isna().sum() == 8


def test_sparse_events():
    raw = pd.DataFrame({"userId": [1, 2], "movieId": [1, 2],
                        "rating": [4, None], "timestamp": [1, 2]})
    before = raw.copy()
    result = prepare_events(raw)
    pd.testing.assert_frame_equal(raw, before)
    pd.testing.assert_frame_equal(result[raw.columns], before)
    assert str(result.event_time.dt.tz) == "UTC"


def test_invalid_times():
    events = pd.DataFrame({"timestamp": [-1, 0, None, "bad", 1.5, 9999999999]})
    assert prepare_events(events).event_time.isna().all()


@pytest.mark.parametrize("column,value,issue", [
    ("rating", 4.25, "Invalid ratings"),
    ("movieId", -1, "ratings unknown movie IDs"),
    ("timestamp", -1, "ratings invalid timestamps"),
])
def test_bad_event(tables, column, value, issue):
    ratings = tables["ratings"].copy()
    ratings.loc[0, column] = value
    passed, report = audit({**tables, "ratings": ratings})
    assert not passed and f"{issue}: 1" in report


def test_duplicate_pair(tables):
    ratings = tables["ratings"].copy()
    keys = ["userId", "movieId"]
    ratings.loc[1, keys] = ratings.loc[0, keys]
    passed, report = audit({**tables, "ratings": ratings})
    assert not passed and "Duplicate user/movie ratings: 1" in report
