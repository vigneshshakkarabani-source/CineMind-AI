"""Apply all restrictions in catalog order before top-k."""
import numpy as np


class RecommendationFilter:
    def __init__(self,engine,resolver,metadata=None):
        self.engine,self.metadata = engine,metadata
        self.content = engine.models["content"]
        self.years = np.array([resolver.years[i] or 0 for i in self.content.ids])

    def eligible(self,state,extra=()):
        model = self.content
        blocked = set(extra)
        for key in ("liked","disliked","seen","skipped","seed","excluded"):
            blocked.update(getattr(state,key+"_movie_ids"))
        rows = model.candidates(state.user_id,blocked)
        keep = np.ones(len(rows),bool)
        for genres,excluded in [(state.required_genres,False),(state.excluded_genres,True)]:
            if genres:
                cols = [model.vocabulary.index(g) for g in genres]
                flags = model.features[np.ix_(rows,cols)].astype(bool)
                if excluded:
                    keep &= ~flags.any(axis=1)
                else:
                    keep &= flags.all(axis=1) if state.genre_logic=="AND" else flags.any(axis=1)
        years = self.years[rows]
        if state.minimum_year or state.maximum_year:
            keep &= (years>0)&(years>=(state.minimum_year or 0))&(years<=(state.maximum_year or 2100))
        if state.maximum_runtime_minutes:
            if not self.metadata:
                return rows[:0]
            for pos,row in enumerate(rows):
                runtime = self.metadata.runtime(int(model.ids[row]))
                keep[pos] &= runtime is not None and 0<runtime<=state.maximum_runtime_minutes
        return rows[keep]
