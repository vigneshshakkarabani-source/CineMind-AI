import pandas as pd
import pytest
from src.data_split import chronological_split, validate_split
from src.loading import load_tables


def test_ties_and_short_history():
    r = pd.DataFrame(dict(userId=[1]*11+[2]*3, movieId=range(14),
                          timestamp=list(range(10))+[8,1,2,3]))
    parts = chronological_split(r)
    assert [len(p) for p in parts] == [10,2,2]
    assert parts[1].timestamp.tolist() == [8,8]
    with pytest.raises(ValueError):
        validate_split(r, tuple(reversed(parts)))
    with pytest.raises(AssertionError):
        validate_split(r, parts[:-1])


def test_full_partition_against_independent_group_slices():
    r = load_tables()["ratings"]
    parts = chronological_split(r)
    again = chronological_split(r.sample(frac=1, random_state=7))
    for a,b in zip(parts,again):
        pd.testing.assert_frame_equal(a,b)
    expected = [set(),set(),set()]
    for uid, frame in r.groupby("userId"):
        times = sorted(frame.timestamp.unique())
        i,j = int(.8*len(times)),int(.9*len(times))
        for target, group in zip(expected,[times[:i],times[i:j],times[j:]]):
            target.update((uid,t) for t in group)
    for part, groups in zip(parts,expected):
        assert set(zip(part.userId,part.timestamp)) == groups
    assert sum(map(len,parts)) == len(r)
