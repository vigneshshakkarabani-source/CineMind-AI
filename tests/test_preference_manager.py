import pytest
from src.conversation.schemas import PreferenceUpdate,ConversationState,MovieReference
from src.conversation.preference_manager import PreferenceManager


def test_operations():
    s = ConversationState(session_id="new")
    p = PreferenceManager(s)
    p.add_liked_movie(1)
    p.exclude_genre("Horror")
    p.set_year_range(2011)
    p.set_year_range(maximum=2019)
    p.remove_genre_exclusion("Horror")
    assert not s.excluded_genres and s.minimum_year==2011 and s.maximum_year==2019
    p.add_required_genre("Action")
    p.apply_update(PreferenceUpdate(field="required_genres",operation="keep"))
    p.exclude_genre("Action")
    with pytest.raises(ValueError):
        p.validate_preferences()
    p.clear_filters()
    assert s.seed_movie_ids==[1] and s.minimum_year is None
    p.clear_preferences()
    assert not s.liked_movie_ids


@pytest.mark.parametrize("field,op,v",[("minimum_year","replace",1500),
    ("preferred_genres","add",["Magic"]),("maximum_runtime_minutes","replace",-1),
    ("minimum_year","force",2000),("minimum_year","clear",2000)])
def test_invalid(field,op,v):
    with pytest.raises(ValueError):
        PreferenceUpdate(field=field,operation=op,value=v)
    with pytest.raises(ValueError):
        MovieReference(position=0)
