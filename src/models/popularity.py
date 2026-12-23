"""Positive-count baseline, compatible with the Phase 2 pickle."""
from pathlib import Path
import pickle
from .base import BaseRecommender


class PopularityRecommender(BaseRecommender):
    name = "popularity"

    def fit(self, train, movies):
        super().fit(train,movies)
        self.ranking = movies[["movieId","title","genres"]].copy()
        self.ranking["score"] = [int(self.votes[self.index[i]]) for i in movies.movieId]
        self.ranking.sort_values(["score","movieId"],ascending=[False,True],inplace=True)
        return self

    def __setstate__(self,state):
        self.__dict__.update(state)
        self._catalog(self.ranking)

    def components(self,user_id,rows,**kwargs):
        return self.votes[rows], {}

    def get_popular_movies(self,k=10):
        return self.recommend(None,k)

    def save_model(self,path):
        Path(path).write_bytes(pickle.dumps(self))

    @classmethod
    def load_model(cls,path):
        return pickle.loads(Path(path).read_bytes())
