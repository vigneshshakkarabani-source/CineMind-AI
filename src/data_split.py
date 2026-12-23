"""Per-user temporal holdouts with indivisible timestamp groups."""
import pandas as pd


def chronological_split(ratings: pd.DataFrame) -> tuple[pd.DataFrame, ...]:
    """Floor cumulative boundaries with exact integer arithmetic."""
    r = ratings.sort_values(["userId", "timestamp", "movieId"]).reset_index(drop=True)
    times = r.groupby("userId").timestamp
    rank = times.rank(method="dense")
    n = times.transform("nunique")
    early, middle = rank <= n * 8 // 10, rank <= n * 9 // 10
    parts = tuple(r[mask].reset_index(drop=True) for mask in (early, middle & ~early, ~middle))
    validate_split(ratings, parts)
    return parts


def validate_split(source: pd.DataFrame, parts: tuple[pd.DataFrame, ...]) -> None:
    """Verify exact row identity, disjoint pairs and strict cross-partition order."""
    keys = ["userId", "movieId"]
    joined = pd.concat(parts, ignore_index=True)
    if joined.duplicated(keys).any() or joined.timestamp.isna().any():
        raise ValueError("Duplicate rating pair or missing timestamp")
    pd.testing.assert_frame_equal(joined.set_index(keys).sort_index(),
                                  source.set_index(keys).sort_index())
    for i, left in enumerate(parts):
        for right in parts[i+1:]:
            end, start = left.groupby("userId").timestamp.max().align(
                right.groupby("userId").timestamp.min(), join="inner")
            if (end >= start).any():
                raise ValueError("Overlapping or reversed timestamp groups")
