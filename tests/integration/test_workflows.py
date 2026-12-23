import requests
from src.utils.model_utils import REPORT,read


def test_anonymous_onboarding(live_api):
    sid = live_api.create_session()["session_id"]
    fav = [1,2571,74458]
    r = live_api.get_recommendations(sid,favorite_movie_ids=fav,excluded_genres=["Horror"],minimum_year=1990)
    assert r["model_used"]=="content" and r["count"]==10
    assert not set(fav)&set(r["last_recommendation_ids"])
    assert all("Horror" not in m["genres"] and m["year"]>=1990 for m in r["recommendations"])


def test_viewer_and_feedback(live_api):
    s = live_api.create_session(1)
    sid = s["session_id"]
    current = live_api.get_recommendations(sid)
    for action in ("like","dislike","seen","skip"):
        i = current["last_recommendation_ids"][0]
        current = live_api.submit_feedback(sid,i,action)
        assert i not in current["last_recommendation_ids"]
    row = current["recommendations"][0]
    assert row["explanation"] in live_api.submit_feedback(sid,row["movieId"],"why")["message"]
    assert live_api.reset_session(sid)["profile"]==s["profile"]
    assert live_api.get_session(sid)["active_preferences"]==s["active_preferences"]


def test_turns_and_profiles(live_api):
    a,b = live_api.create_session(),live_api.create_session(2)
    for msg in ["I liked Shutter Island.","Only films from 2000 onward.","Skip horror."]:
        result = live_api.send_chat_message(a["session_id"],msg)
    assert result["active_filters"]=={"minimum_year":2000,"excluded_genres":["Horror"]}
    after = live_api.send_chat_message(a["session_id"],"I have seen the first movie")
    assert after["active_preferences"]["seen_movie_ids"]==result["last_recommendation_ids"][:1]
    last = live_api.send_chat_message(a["session_id"],"Actually horror is fine.")
    assert last["active_filters"]=={"minimum_year":2000}
    assert live_api.get_session(b["session_id"])==b


def test_validation_reports(live_api):
    assert live_api.get_analytics()["validation"]==read(REPORT/"model_comparison.json")
    assert requests.get(live_api.url+"/docs",timeout=4).status_code==200
    assert requests.get(live_api.url+"/redoc",timeout=4).status_code==200
