"""Adapt web edits to the Phase 4 preferences and scorer."""
from src.conversation.preference_manager import PreferenceManager
from src.conversation.schemas import ParsedIntent
from backend.middleware.error_handler import Problem


def recommend(manager,cat,state,body):
    p = PreferenceManager(state)
    if body.clear_filters:
        p.clear_filters()
    fields = ("preferred_genres","required_genres","excluded_genres","excluded_movie_ids",
              "minimum_year","maximum_year","genre_logic")
    for key in fields:
        if key in body.model_fields_set:
            value = getattr(body,key)
            setattr(state,key,list(dict.fromkeys(value)) if isinstance(value,list) else value)
    for i in state.excluded_movie_ids:
        cat.get(i)
    for i in body.favorite_movie_ids or []:
        cat.get(i)
        p.add_liked_movie(i)
    if "similar_to" in body.model_fields_set:
        state.seed_movie_ids = list(state.liked_movie_ids)
        if body.similar_to:
            cat.get(body.similar_to)
            p.mark("seed_movie_ids",body.similar_to)
    if p.detect_conflicts() or set(state.preferred_genres)&set(state.excluded_genres):
        raise Problem(409,"CONFLICT",p.detect_conflicts() or "A preferred genre is also excluded.")
    state.web_strategy = body.model or state.web_strategy
    state.web_count = body.top_k
    intent = ParsedIntent(intents=["more_recommendations" if body.more else "recommend_movies"],top_k=body.top_k)
    return manager._apply(state,intent,[],"/more" if body.more else "/recommend","rule_based",[])
