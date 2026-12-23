import streamlit as st
from frontend.components.state import S,recommend,feedback
from frontend.components.movie_card import card


def render():
    st.title("My Favorites")
    st.caption("These lists belong to your current session. A reset, expiration or backend restart clears them.")
    if st.button("Recommend from my favorites",type="primary"):
        recommend(model="auto",similar_to=None)
    p = S.current["active_preferences"]
    labels = ["Liked","Seen","Skipped","Disliked"]
    for tab,label,action in zip(st.tabs(labels),labels,["like","seen","skip","dislike"]):
        with tab:
            ids = p[label.lower()+"_movie_ids"]
            if not ids:
                st.caption("No titles in this list yet.")
                continue
            pages = (len(ids)+8)//9
            page = st.number_input("Page",1,pages,1,key=f"pick_{action}{S.version}") if pages>1 else 1
            for i in ids[(page-1)*9:page*9]:
                a,b = st.columns([2,1])
                with a:
                    card(S.api.get_movie_details(i),label,False)
                if b.button("Undo "+action,key=f"reverse{action}{i}"):
                    feedback(i,action,True)
