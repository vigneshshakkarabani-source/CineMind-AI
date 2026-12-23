"""Genre-only cosine profiles, never fitted on held-out feedback."""
import numpy as np
from .base import BaseRecommender


class ContentBasedRecommender(BaseRecommender):
    name = "content"

    def fit(self,train,movies):
        super().fit(train,movies)
        self.vocabulary = sorted(set().union(*self.genres))
        self.features = np.array([[g in row for g in self.vocabulary] for row in self.genres],float)
        self.unit = self.features/np.maximum(1,np.linalg.norm(self.features,axis=1,keepdims=True))
        self.profiles = {u:self.build_profile_from_movies(ids) for u,ids in self.liked.items()}
        return self

    def get_movie_features(self,movie_id):
        return self.features[self.index[movie_id]].copy()

    def build_profile_from_movies(self,movie_ids):
        rows = [self.index[i] for i in dict.fromkeys(movie_ids) if i in self.index]
        return self.features[rows].mean(axis=0) if rows else np.zeros(len(self.vocabulary))

    def build_profile_from_genres(self,genres):
        names = {g.strip().casefold() for g in genres}
        return np.array([g.casefold() in names for g in self.vocabulary],float)

    def build_user_profile(self,user_id):
        return self.profiles.get(user_id,np.zeros(len(self.vocabulary))).copy()

    def get_user_preferred_genres(self,user_id):
        p = self.build_user_profile(user_id)
        return [self.vocabulary[i] for i in np.argsort(-p,kind="stable") if p[i]>0]

    def components(self,user_id,rows,favorite_movie_ids=None,preferred_genres=None,**kwargs):
        seeds = list(favorite_movie_ids or [])
        specified = self.build_profile_from_genres(preferred_genres or [])
        profile = self.build_profile_from_movies(seeds)+specified
        if not profile.any():
            profile = self.build_user_profile(user_id)
            seeds = self.liked.get(user_id,[])
        if not profile.any():
            return self.votes[rows],dict(fallback="No usable genre profile, using popularity")
        scores = np.einsum("ij,j->i",self.unit,profile/np.linalg.norm(profile))[rows]
        return scores.round(14),dict(profile=profile,seeds=seeds,specified=specified,scores=scores)

    def evidence(self,uid,row,pos,context):
        if "profile" not in context:
            return {}
        shared = [g for g,x in zip(self.vocabulary,self.features[row]*context["profile"]) if x]
        matched = [g for g,x in zip(self.vocabulary,self.features[row]*context["specified"]) if x]
        refs = [int(i) for i in context["seeds"] if i in self.index and
                set(shared).intersection(self.genres[self.index[i]])][:3]
        return dict(shared_genres=shared,matching_preferences=matched,
                    source_movie_ids=refs,cosine=float(context["scores"][pos]))

    def recommend_similar_movies(self,movie_id,top_k=10,exclude_ids=None):
        if movie_id not in self.index:
            raise ValueError("Unknown seed")
        return self.recommend(None,top_k,favorite_movie_ids=[movie_id],exclude_ids=exclude_ids)
