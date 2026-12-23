import streamlit as st
from .state import S,recommend
from .art import chips


def options(scope):
    f = S.current["active_filters"]
    key = f"filter_{scope}_{S.version}"
    left,right = st.columns(2)
    with left:
        pref = st.multiselect("Prefer genres",S.genres,S.current["active_preferences"]["preferred_genres"],key=key+"p")
        req = st.multiselect("Require genres",S.genres,f.get("required_genres",[]),key=key+"r")
    with right:
        avoid = st.multiselect("Avoid genres",S.genres,f.get("excluded_genres",[]),key=key+"x")
        logic = st.radio("Required genres",["AND","OR"],horizontal=True,index=int(f.get("genre_logic")=="OR"),key=key+"l")
    d = S.analytics["dataset"]
    enabled = st.checkbox("Restrict release years",value=bool(f.get("minimum_year") or f.get("maximum_year")),key=key+"e")
    low,high = None,None
    if enabled:
        lo = min(d["first_year"],f.get("minimum_year",2100),f.get("maximum_year",2100))
        hi = max(d["last_year"],f.get("minimum_year",0),f.get("maximum_year",0))
        low,high = st.slider("Release years",lo,hi,(f.get("minimum_year",lo),f.get("maximum_year",hi)),key=key+"y")
    return dict(required_genres=req,preferred_genres=pref,excluded_genres=avoid,
                minimum_year=low,maximum_year=high,genre_logic=logic)


def summary():
    f = S.current["active_filters"]
    p = S.current["active_preferences"]
    labels = ["Prefer "+g for g in p["preferred_genres"]]
    if f.get("required_genres"):
        labels.append((" "+f["genre_logic"]+" ").join(f["required_genres"]))
    if "minimum_year" in f:
        labels.append("From "+str(f["minimum_year"]))
    if "maximum_year" in f:
        labels.append("Through "+str(f["maximum_year"]))
    labels += ["Like: "+S.api.get_movie_details(i)["clean_title"] for i in p["liked_movie_ids"][:3]]
    labels += ["Similar: "+S.api.get_movie_details(i)["clean_title"] for i in p["seed_movie_ids"] if i not in p["liked_movie_ids"]][:1]
    if labels or f.get("excluded_genres"):
        st.html(chips(labels)+chips(["No "+g for g in f.get("excluded_genres",[])],True))
    else:
        st.caption("No active filters")


def remove_controls():
    f = S.current["active_filters"]
    prefs = S.current["active_preferences"]
    choices = {}
    for key in ("required_genres","excluded_genres","preferred_genres"):
        values = f.get(key,prefs.get(key,[]))
        for g in values:
            choices[key.replace("_genres","").capitalize()+" "+g] = {key:[v for v in values if v!=g]}
    for key in ("minimum_year","maximum_year"):
        if key in f:
            choices[key.replace("_"," ").capitalize()] = {key:None}
    if choices:
        with st.expander("Remove a preference"):
            chosen = st.selectbox("Active preference",list(choices))
            if st.button("Remove selected"):
                recommend("AI Movie Assistant",**choices[chosen])
