import streamlit as st
from frontend.components.art import scene,stats
from frontend.components.movie_card import grid
from frontend.components.state import S,go,recommend


def render():
    st.html('<section class="cinema">'+scene(1000000,0,True)+
        '<div class="intro"><div class="eyebrow">Your personal cinema</div>'
        '<h1>Discover Your Next<br><span>Favorite Movie</span></h1>'
        '<p>Start with a film you love. Explore the catalog by genre, refine your picks and see why each title fits.</p></div></section>')
    a,b,c = st.columns(3)
    if a.button("Get Recommendations",type="primary",icon=":material/auto_awesome:",width="stretch"):
        recommend()
    if b.button("Chat with AI",icon=":material/chat_bubble:",width="stretch"):
        go("AI Movie Assistant")
    if c.button("Explore Movies",icon=":material/explore:",width="stretch"):
        go("Discover")
    stats(S.analytics["dataset"])
    st.subheader("Popular on MovieLens")
    st.caption("Most rated in the MovieLens training data · Original title art")
    grid(S.popular,"home",controls=False)
    st.subheader("Explore a genre")
    for col,g in zip(st.columns(5),["Action","Drama","Comedy","Thriller","Sci-Fi"]):
        if col.button(g,width="stretch"):
            recommend(required_genres=[g])
    st.subheader("How your list takes shape")
    for col,(title,text) in zip(st.columns(2),[("Personalized picks","Favorite titles shape a genre profile. Give feedback to adjust the next list."),
        ("Conversation and evidence","Describe your preferences in chat. Ask why a film fits to see matching genres or verified rating counts.")]):
        with col:
            st.markdown("**"+title+"**")
            st.caption(text)
