import streamlit as st
from frontend.components.art import scene,stats,photo
from html import escape
from frontend.components.movie_card import grid
from frontend.components.state import S,go,recommend


def render():
    films = S.popular
    index = S.get("spotlight", 0) % len(films)
    film = films[index]
    title = escape(film.get("clean_title") or film["title"])
    genres = escape(" / ".join(film["genres"][:3]))
    st.html('<section class="cinema">'+scene(film["movieId"],index%5,True)+
            photo(film["movieId"],banner=True)+
            f'<div class="intro"><div class="eyebrow">MovieLens spotlight &nbsp; {index+1} / {len(films)}</div>'
            f'<h1>{title}</h1><p>{film["year"] or ""} &nbsp; {genres}</p></div></section>')
    def move(step):
        S.spotlight = (index + step) % len(films)
    left,center,right = st.columns([1,2,1])
    left.button("Previous",on_click=move,args=(-1,),width="stretch")
    if center.button("More like this",width="stretch"):
        recommend(similar_to=film["movieId"],model="auto")
    right.button("Next",on_click=move,args=(1,),width="stretch")
    a,b,c = st.columns(3)
    if a.button("Get Recommendations",type="primary",icon=":material/auto_awesome:",width="stretch"):
        recommend()
    if b.button("Chat with AI",icon=":material/chat_bubble:",width="stretch"):
        go("AI Movie Assistant")
    if c.button("Explore Movies",icon=":material/explore:",width="stretch"):
        go("Discover")
    stats(S.analytics["dataset"])
    st.subheader("Popular on MovieLens")
    st.caption("Most rated in the MovieLens training data")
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
