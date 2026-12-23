"""Session scores are separate from the frozen Phase 3 benchmark."""
import numpy as np
from src.models.base import top
from src.conversation.schemas import RecommendationResponse
from src.conversation.response_generator import explain_chat
from .filters import RecommendationFilter


class SessionReranker:
    def __init__(self,engine,resolver,penalty):
        self.engine,self.penalty = engine,penalty
        self.filters = RecommendationFilter(engine,resolver)

    def rank(self,s,k,more=False):
        rows = self.filters.eligible(s,s.displayed if more else ())
        if not len(rows):
            return []
        c = self.filters.content
        seeds = list(dict.fromkeys(s.liked_movie_ids+s.seed_movie_ids))
        profile = c.build_profile_from_movies(seeds)+c.build_profile_from_genres(s.preferred_genres)
        if profile.any():
            name = "content"
        elif len(c.seen.get(s.user_id,()))>=5:
            name = self.engine.selection["model"]
        else:
            name = "popularity"
        requested = s.web_strategy
        if requested!="auto":
            name = requested
            if requested in ("collaborative","hybrid") and s.user_id not in c.seen:
                name = "content" if profile.any() else "popularity"
            if name=="content" and not profile.any() and not c.build_user_profile(s.user_id).any():
                name = "popularity"
        model = self.engine.models[name]
        raw,ctx = model.components(s.user_id,rows,favorite_movie_ids=seeds,preferred_genres=s.preferred_genres)
        if name=="popularity":
            base = raw/max(1,model.votes.max())
        elif name=="collaborative":
            base = np.clip((raw-.5)/4.5,0,1)
        else:
            base = raw.clip(0,1)
        if profile.any() and name!="content":
            content_sim = np.einsum("ij,j->i",c.unit,profile/np.linalg.norm(profile))[rows]
            base = .8*base+.2*content_sim
        similarity = np.zeros(len(rows))
        for i in s.disliked_movie_ids:
            sim = np.einsum("ij,j->i",c.unit,c.unit[c.index[i]])[rows]
            similarity = np.maximum(similarity,sim)
        adjusted = base-self.penalty*similarity
        result = []
        for rank,pos in enumerate(top(adjusted.round(14),k),1):
            j = rows[pos]
            genres = c.genres[j]
            year = int(self.filters.years[j]) or None
            evidence = dict(model=name,raw_score=float(raw[pos]),base_normalized_score=float(base[pos]),
                similarity_to_disliked=float(similarity[pos]),penalty=float(self.penalty*similarity[pos]),
                positive_count=int(c.votes[j]),year=year,year_filtered=bool(s.minimum_year or s.maximum_year),
                required_matches=sorted(set(genres)&set(s.required_genres)),
                matching_preferences=sorted(set(genres)&set(s.preferred_genres)))
            if name=="content":
                evidence["cosine"] = float(raw[pos])
            for seed in seeds:
                row = c.index[seed]
                shared = sorted(set(c.genres[row])&set(genres))
                if shared:
                    evidence.update(source_movie_id=seed,source_title=c.titles[row],shared_genres=shared,
                                    liked_source=seed in s.liked_movie_ids)
                    break
            result.append(RecommendationResponse(rank=rank,movieId=int(c.ids[j]),title=c.titles[j],
                genres=genres,year=year,score=float(adjusted[pos]),model=name,evidence=evidence,
                explanation=explain_chat(evidence)))
        return result
