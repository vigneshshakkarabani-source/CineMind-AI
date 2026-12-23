"""Movie cards with local posters, optional remote artwork and illustrated fallbacks."""
from html import escape
import streamlit as st
from .art import scene,chips,photo
from .state import S,feedback,recommend,go


def artwork(movie):
    genres = movie["genres"]
    primary = genres[0] if genres else ""
    style = {"Action":1,"Adventure":3,"Animation":2,"Crime":4,"Comedy":2,
             "Thriller":1,"Drama":0}.get(primary,movie["movieId"]%5)
    title = movie.get("clean_title") or movie["title"].removesuffix(f" ({movie['year']})")
    rank = movie.get("rank")
    badge = f"<b>#{rank:02d}</b>" if rank else ""
    mean = movie["training_average"]
    rating = f"&#9733; {mean:.2f} / 5" if mean is not None else "Unrated"
    poster = photo(movie["movieId"])
    layout = "print poster" if poster else "print"
    st.html(f'<div class="{layout}">'+scene(movie["movieId"],style)+poster+badge+
            '</div><div class="film-title">'+escape(title)+'</div>'+
            f'<div class="filmmeta">{movie["year"] or "Year unknown"} <span class="stars">{rating}</span>'
            f'{movie["training_count"]:,} training votes</div>'+chips(genres or ["No listed genres"]))


def card(movie,scope,controls=True,discovery=False):
    i = movie["movieId"]
    key = f"event_{scope}_{i}_{S.version}"
    with st.container(border=True):
        artwork(movie)
        if movie.get("explanation"):
            st.html('<div class="info">'+escape(movie["explanation"])+'</div>')
        if controls:
            actions = ["Like","Dislike","Seen","Similar","Ask"] if discovery else ["Like","Dislike","Skip","Seen","Why?"]
            def selected():
                S.pending_action = (key,S[key][-1] if S[key] else None)
            st.pills("Movie actions",actions,key=key,selection_mode="multi",label_visibility="collapsed",on_change=selected,
                              help="Choose an action for "+movie["title"])
            choice = None
            if S.get("pending_action",(None,))[0]==key:
                _,choice = S.pop("pending_action")
            if choice=="Similar":
                recommend(similar_to=i,model="auto")
            elif choice=="Ask":
                S.ask_movie = movie
                go("AI Movie Assistant")
            elif choice:
                feedback(i,choice.lower().rstrip("?"))
        with st.expander("Movie details"):
            st.text(movie["title"])
            st.caption(f"MovieLens ID {i}  /  {movie['positive_count'] if 'positive_count' in movie else movie['evidence']['positive_count']} training votes of four stars or higher")
            if movie.get("model"):
                st.caption("Ranking model: "+movie["model"])
            if st.button("Find similar",key=key+"_similar",width="stretch"):
                recommend(similar_to=i,model="auto")


def grid(items,scope,controls=True,discovery=False,cols=3):
    for n in range(0,len(items),cols):
        for column,movie in zip(st.columns(cols),items[n:n+cols]):
            with column:
                card(movie,scope,controls,discovery)
