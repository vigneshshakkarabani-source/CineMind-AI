"""Common catalog order, deterministic top-k and evidence assembly."""
from abc import ABC, abstractmethod
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from src.recommendation.explanations import explain

FIELDS = ["rank","movieId","title","genres","score","model","evidence","explanation"]


def top(scores: np.ndarray, k: int) -> np.ndarray:
    """Input is in ascending ID order. Include boundary ties before stable sorting."""
    if k < 0 or not np.isfinite(scores).all():
        raise ValueError("Invalid k or scores")
    if not k or not len(scores):
        return np.array([], dtype=int)
    cut = np.partition(scores, -min(k,len(scores)))[-min(k,len(scores))]
    pool = np.flatnonzero(scores >= cut)
    return pool[np.argsort(-scores[pool], kind="stable")[:k]]


class BaseRecommender(ABC):
    @abstractmethod
    def fit(self, train: pd.DataFrame, movies: pd.DataFrame):
        if movies.movieId.duplicated().any() or train.duplicated(["userId","movieId"]).any():
            raise ValueError("Duplicate catalog or rating")
        self.seen = train.groupby("userId").movieId.agg(set).to_dict()
        counts = train.loc[train.rating>=4,"movieId"].value_counts()
        self._catalog(movies.assign(score=movies.movieId.map(counts).fillna(0).astype(int)))
        self.liked = train[train.rating>=4].groupby("userId").movieId.agg(list).to_dict()
        return self

    def _catalog(self, frame):
        data = frame.sort_values("movieId")
        self.ids = data.movieId.to_numpy()
        self.index = dict(zip(self.ids.tolist(),range(len(data))))
        self.votes = data.score.to_numpy(dtype=float)
        self.titles = data.title.fillna("Unknown title").tolist()
        self.genres = [sorted(set(g.split("|")) - {"","(no genres listed)"})
                       for g in data.genres.fillna("")]

    def candidates(self, user_id, exclude_ids=()):
        mask = np.ones(len(self.ids),bool)
        blocked = self.seen.get(user_id,set()).union(exclude_ids or ())
        mask[[self.index[i] for i in blocked if i in self.index]] = False
        return np.flatnonzero(mask)

    @abstractmethod
    def components(self, user_id, rows, **kwargs):
        """Return scores aligned to catalog offsets and evidence context."""

    def score_candidates(self, user_id, candidate_ids=None, **kwargs):
        rows = (self.candidates(user_id) if candidate_ids is None else
                np.array([self.index[i] for i in candidate_ids],dtype=int))
        return self.components(user_id, rows, **kwargs)[0]

    def evidence(self, uid, row, pos, context):
        return {}

    def recommend(self, user_id=None, k=10, *, top_k=None, exclude_ids=None,
                  favorite_movie_ids=None, preferred_genres=None, **kwargs):
        seeds = list(favorite_movie_ids or [])
        rows = self.candidates(user_id, set(exclude_ids or ()).union(seeds))
        scores, ctx = self.components(user_id, rows, favorite_movie_ids=seeds,
                                      preferred_genres=preferred_genres, **kwargs)
        records = []
        for rank, pos in enumerate(top(scores,k if top_k is None else top_k),1):
            j = rows[pos]
            info = dict(positive_count=int(self.votes[j]), ranking_model=self.name)
            if ctx.get("fallback"):
                info["fallback"] = ctx["fallback"]
            info.update(self.evidence(user_id,j,pos,ctx))
            records.append([rank,int(self.ids[j]),self.titles[j],self.genres[j],
                            float(scores[pos]),self.name,info,explain(self.name,info)])
        return pd.DataFrame(records,columns=FIELDS)

    def save_model(self, path: Path):
        joblib.dump(self,path)

    @classmethod
    def load_model(cls, path: Path):
        model = joblib.load(path)
        if not isinstance(model,cls):
            raise ValueError("Wrong model artifact")
        return model
