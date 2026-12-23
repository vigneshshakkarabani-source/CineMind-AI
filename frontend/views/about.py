import streamlit as st


def render():
    st.title("About "+st.session_state.health["app_name"])
    st.write("Finding a film in a large catalog is difficult when most titles have little feedback. This local research demo helps you narrow the choice and understand each suggestion.")
    st.subheader("What drives the rankings")
    st.markdown("""
- **Popularity** counts training ratings of at least four stars.
- **Collaborative filtering** learns viewer and movie factors plus rating biases from observed pairs.
- **Content-based ranking** compares genre vectors to favorite films.
- **Hybrid ranking** blends percentile ranks over the same eligible movies.
- **Conversation** uses local language rules first. An optional language model can extract preferences from unresolved messages. Movie IDs and rankings come from the local engine.
- **Feedback** removes seen and skipped titles. A dislike also reduces scores for genre overlap.
""")
    st.subheader("Local architecture")
    st.write("Streamlit and Plotly communicate over HTTP with a single FastAPI worker. Python, NumPy, pandas and scikit-learn power the catalog and scoring. Session memory ends on reset, expiration or server restart.")
    st.subheader("Catalog and attribution")
    st.write("GroupLens MovieLens ml-latest-small contains historical feedback through 2018. New releases outside this snapshot are unavailable. Saved artwork works offline. Online artwork uses MetaHub for missing posters and backdrops. Some titles use promotional art or a still. Runtime, streaming, language and cast information are unavailable.")
    st.markdown("Harper, F. Maxwell, and Joseph A. Konstan. [The MovieLens Datasets: History and Context.](https://doi.org/10.1145/2827872) 2015.")
    st.caption("The MovieLens README and original license terms are preserved inside data/raw/ml-latest-small.zip.")
