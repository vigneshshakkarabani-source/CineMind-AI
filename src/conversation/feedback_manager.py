"""Idempotent item feedback. WHY is a read-only action."""
from .preference_manager import PreferenceManager


class FeedbackManager:
    fields = {"LIKE":"liked","DISLIKE":"disliked","SEEN":"seen","SKIP":"skipped"}

    def apply(self,state,movie_id,action,undo=False):
        if action=="WHY":
            return state.last_recommendation_evidence.get(movie_id)
        p = PreferenceManager(state)
        label = self.fields[action]
        if undo:
            p.mark(label+"_movie_ids",movie_id,True)
            if action=="LIKE":
                p.mark("seed_movie_ids",movie_id,True)
        else:
            getattr(p,"add_"+label+"_movie")(movie_id)
