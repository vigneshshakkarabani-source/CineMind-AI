"""HTTP-only Streamlit application."""
import sys
from pathlib import Path
from html import escape
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from frontend.config import CONFIG
from frontend.services.api_client import APIClient,APIError
from frontend.components.state import S,PAGES,replace_session
from frontend.components import sidebar
from frontend.views import home,discover,chat,recommendations,favorites,analytics,about

st.set_page_config(page_title=CONFIG.app_name+" \u2014 Intelligent Movie Recommender",page_icon=":material/movie:",
                   layout="wide",initial_sidebar_state="auto")
st.html(ROOT/"frontend/assets/styles.css")


def main():
    if "api" not in S:
        S.api = APIClient(CONFIG.api_url,CONFIG.request_timeout+5)
    S.health = S.api.health_check()
    if "current" not in S:
        replace_session(S.api.create_session())
    else:
        S.current = S.api.get_session(S.current["session_id"])
    if S.get("catalog_version")!=S.health["catalog_version"]:
        S.models = S.api.get_models()
        S.genres = S.api.get_genres()
        S.analytics = S.api.get_analytics()
        S.popular = S.api.search_movies(limit=3,sort="popular")["movies"]
        S.catalog_version = S.health["catalog_version"]
    sidebar.render()
    st.sidebar.toggle("Online movie artwork", value=True, key="online_art",
                      help="Saved posters always work offline. Allow MetaHub to load missing posters and banner images.")
    provider = S.health["conversation_provider"]
    status = "Offline language rules" if provider.startswith("rule_based") else provider+" enabled"
    st.html('<div class="brandline"><span>'+escape(S.health["app_name"])+' &nbsp; / &nbsp; '+escape(S.page)+
            '</span><span class="online">'+escape(status)+'</span></div>')
    if "fallback" in provider:
        st.warning("Language provider unavailable. Offline support is active.")
    if S.notice:
        st.info(S.notice)
        S.notice = ""
    for warning in S.warning:
        st.warning(warning)
    S.warning = []
    pages = dict(zip(PAGES,[home,discover,chat,recommendations,favorites,analytics,about]))
    pages[S.page].render()


try:
    main()
except APIError as exc:
    st.error(str(exc))
    if exc.code=="SESSION_NOT_FOUND":
        if st.button("Start a new session"):
            S.pop("current",None)
            st.rerun()
    elif st.button("Retry connection"):
        st.rerun()
