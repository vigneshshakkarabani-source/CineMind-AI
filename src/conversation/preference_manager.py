"""Operations on a private turn snapshot. Omitted fields never reset."""
from .schemas import UserPreferences, PreferenceUpdate

FILTERS = ("required_genres","excluded_genres","minimum_year","maximum_year",
           "maximum_runtime_minutes","excluded_movie_ids","genre_logic")


class PreferenceManager:
    def __init__(self,state):
        self.state = state

    def apply_update(self,update: PreferenceUpdate):
        key,op,value = update.field,update.operation,update.value
        old = getattr(self.state,key)
        if op=="keep":
            return
        if op=="clear":
            value = getattr(UserPreferences(),key)
        elif op=="add":
            value = list(dict.fromkeys(old+value))
        elif op=="remove":
            value = [x for x in old if x not in value]
        setattr(self.state,key,value)

    def _change(self,field,value,op="add"):
        self.apply_update(PreferenceUpdate(field=field,operation=op,value=[value]))

    def add_preferred_genre(self,g):
        self._change("preferred_genres",g)

    def add_required_genre(self,g):
        self._change("required_genres",g)

    def exclude_genre(self,g):
        self._change("excluded_genres",g)

    def remove_genre_exclusion(self,g):
        self._change("excluded_genres",g,"remove")

    def set_year_range(self,minimum=None,maximum=None):
        for key,v in [("minimum_year",minimum),("maximum_year",maximum)]:
            if v is not None:
                self.apply_update(PreferenceUpdate(field=key,operation="replace",value=v))

    def clear_year_range(self):
        self.state.minimum_year = self.state.maximum_year = None

    def clear_filters(self):
        for k in FILTERS:
            setattr(self.state,k,getattr(UserPreferences(),k))

    def clear_preferences(self):
        for k in UserPreferences.model_fields:
            setattr(self.state,k,getattr(UserPreferences(),k))

    def mark(self,field,movie_id,remove=False):
        values = getattr(self.state,field)
        if remove:
            values[:] = [v for v in values if v!=movie_id]
        elif movie_id not in values:
            values.append(movie_id)

    def add_liked_movie(self,i):
        self.mark("disliked_movie_ids",i,True)
        self.mark("liked_movie_ids",i)
        self.mark("seed_movie_ids",i)

    def add_disliked_movie(self,i):
        self.mark("liked_movie_ids",i,True)
        self.mark("seed_movie_ids",i,True)
        self.mark("disliked_movie_ids",i)

    def add_seen_movie(self,i):
        self.mark("seen_movie_ids",i)

    def add_skipped_movie(self,i):
        self.mark("skipped_movie_ids",i)

    def detect_conflicts(self):
        s = self.state
        if s.minimum_year and s.maximum_year and s.minimum_year>s.maximum_year:
            return "The year range is empty. Which year boundary should change?"
        overlap = set(s.required_genres)&set(s.excluded_genres)
        if overlap:
            return "Both required and excluded. Should I allow "+", ".join(sorted(overlap))+"?"

    def validate_preferences(self):
        UserPreferences.model_validate(self.get_active_preferences())
        conflict = self.detect_conflicts()
        if conflict:
            raise ValueError(conflict)

    def get_active_preferences(self):
        return self.state.model_dump(include=set(UserPreferences.model_fields))
