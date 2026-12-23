import streamlit as st
from frontend.components.state import S
from frontend.components.movie_card import grid


def render():
    st.title("Discover")
    st.caption("Browse the historical catalog. Search filters here are independent of your recommendation preferences.")
    if st.button("Clear search filters"):
        for key in list(S):
            if key.startswith("search_"):
                del S[key]
        st.rerun()
    q = st.text_input("Search titles",placeholder="Try The Matrix or Interstelar",key="search_q",max_chars=150)
    a,b,c = st.columns(3)
    include = a.multiselect("Include all",S.genres,key="search_in")
    exclude = b.multiselect("Avoid",S.genres,key="search_out")
    labels = {"match":"Best match","title":"Title A to Z", "title_desc":"Title Z to A",
              "year":"Newest first", "oldest":"Oldest first", "popular":"Most votes",
              "least_votes":"Fewest votes", "rating":"Highest rated", "lowest_rating":"Lowest rated"}
    sort = c.selectbox("Sort by",list(labels),format_func=labels.get,key="search_sort")
    low,high = None,None
    if st.checkbox("Restrict release years",key="search_limit"):
        data = S.analytics["dataset"]
        low,high = st.slider("Year range",data["first_year"],data["last_year"],
            (data["first_year"],data["last_year"]),key="search_years")
    params = dict(include=include,exclude=exclude,sort=sort,minimum_year=low,maximum_year=high)
    if S.get("search_spec")!=(q,params):
        S.search_spec = (q,params)
        S.search_offset = 0
    result = S.api.search_movies(q,limit=9,offset=S.search_offset,**params)
    total = result["total"]
    st.subheader(f"{total:,} results")
    if not total:
        st.info("No titles match. Try a shorter title or change the search filters.")
        return
    if q:
        st.caption("Matches may include spelling suggestions. Confirm the title and year.")
    grid(result["movies"],"discover",discovery=True)
    a,b = st.columns(2)
    if a.button("Previous page",disabled=S.search_offset==0):
        S.search_offset -= 9
        st.rerun()
    if b.button("Next page",disabled=S.search_offset+9>=total):
        S.search_offset += 9
        st.rerun()
