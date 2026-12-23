import streamlit as st
from frontend.components.state import S,recommend,reset
from frontend.components.profile_selector import onboarding
from frontend.components.filter_panel import summary,options
from frontend.components.movie_card import grid


def render():
    st.title("My Recommendations")
    st.caption("Auto starts with popularity. Choose a favorite or preferred genre to rank by genre similarity.")
    current = S.current
    summary()
    if current["user_id"] is None:
        onboarding()
    else:
        with st.expander("Change preferences"):
            params = options("tune")
            if st.button("Apply preferences"):
                recommend(**params)
    labels = {"auto":"Auto","content":"Content-based","hybrid":"Hybrid","collaborative":"Collaborative","popularity":"Popularity"}
    strategies = ["auto"]+S.models["available"]
    a,b = st.columns(2)
    model = a.selectbox("Ranking strategy",strategies,index=strategies.index(current["strategy"]),
                        format_func=labels.get,key=f"pick_method{S.version}")
    k = b.number_input("Results",1,20,current["top_k"],key=f"pick_k{S.version}")
    a,b,c,d = st.columns(4)
    if a.button("Refresh recommendations",type="primary",width="stretch"):
        recommend(model=model,top_k=k)
    if b.button("Show more",width="stretch"):
        recommend(model=model,top_k=k,more=True)
    if c.button("Clear filters",width="stretch"):
        recommend(clear_filters=True)
    if d.button("Start over",width="stretch"):
        reset()
    if current["recommendations"]:
        st.subheader(f"{current['count']} picks · {labels[current['model_used']]}")
        st.caption("Top to bottom, left to right. Stars show the training average.")
        grid(current["recommendations"],"rec")
    elif current["active_filters"]:
        st.info("No matching picks. Change a preference or clear the filters to widen the search.")
    else:
        st.info("Choose your preferences above or refresh for recommendations based on training popularity.")
