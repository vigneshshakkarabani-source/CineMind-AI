import streamlit as st
from .state import S,replace_session,recommend


def profile():
    current = S.current
    options = [None]+S.models["users"]
    selected = st.selectbox("Viewer profile",options,index=options.index(current["user_id"]),
        format_func=lambda x:"Anonymous" if x is None else f"Demo viewer {x}",
        key="pick_profile",help="Switching profiles starts an independent session.")
    if selected!=current["user_id"]:
        replace_session(S.api.create_session(selected))
        st.rerun()
    if selected is not None:
        p = current["profile"]
        st.caption(f"Demo profile · {p['total_ratings']} training ratings · {p['mean_rating']:.2f} average")
        st.caption("Often liked: "+(", ".join(p["favorite_genres"]) or "Not available"))


def onboarding():
    with st.expander("Personalize your picks",expanded=not S.current["recommendations"]):
        st.caption("Search for up to three favorites, or leave these blank for popularity picks.")
        q = st.text_input("Find favorites",key="form_favorite_search",placeholder="Search movie titles")
        if "form_pool" not in S:
            S.form_pool = {}
        if q:
            matches = S.api.search_movies(q,limit=12)["movies"]
            if not matches:
                st.caption("No matching title. Try fewer words.")
            S.form_pool.update({m["movieId"]:m["title"] for m in matches})
        fav = st.multiselect("Favorite movies",list(S.form_pool),format_func=S.form_pool.get,
                             max_selections=3,key="form_seed")
        from .filter_panel import options
        params = options("onboard")
        if st.button("Build my list",type="primary",key="build"):
            recommend(favorite_movie_ids=fav,model="auto",**params)
