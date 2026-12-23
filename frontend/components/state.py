"""Per-tab state. Never cache a session response globally."""
import streamlit as st

S = st.session_state
PAGES = ["Home","Discover","AI Movie Assistant","My Recommendations","My Favorites","Model Analytics","About"]


def go(page):
    S.page = page
    st.rerun()


def replace_session(state):
    for key in list(S):
        if key.startswith(("form_","pick_","search_","filter_","event_")):
            del S[key]
    S.pop("ask_movie",None)
    S.pop("pending_action",None)
    S.current = state
    S.dialog = []
    S.version = S.get("version",0)+1
    S.page = "Home"
    S.notice = ""
    S.warning = []


def update(answer,question=None):
    if question is not None:
        if answer["intent"]=="reset_session":
            S.dialog = []
        else:
            S.dialog = (S.dialog+[(question,answer)])[-10:]
    if answer["intent"]=="reset_session":
        replace_session(S.api.get_session(S.current["session_id"]))
        return
    S.current = S.api.get_session(S.current["session_id"]) if not answer["recommendations"] else answer
    S.version += 1
    S.notice = answer["message"]
    S.warning = answer["warnings"]


def recommend(page="My Recommendations",**params):
    params.setdefault("top_k",S.current["top_k"])
    with st.spinner("Ranking eligible titles..."):
        answer = S.api.get_recommendations(S.current["session_id"],**params)
    update(answer)
    go(page)


def feedback(movie,action,undo=False):
    with st.spinner("Updating your list..."):
        reply = S.api.submit_feedback(S.current["session_id"],movie,action,undo)
    update(reply)
    if S.page=="AI Movie Assistant":
        S.dialog = (S.dialog+[(action.capitalize()+" #"+str(movie),reply)])[-10:]
    st.rerun()


def reset():
    replace_session(S.api.reset_session(S.current["session_id"]))
    st.rerun()
