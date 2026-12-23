import streamlit as st
from frontend.components.state import S,update,reset,recommend
from frontend.components.movie_card import grid
from frontend.components.filter_panel import summary,remove_controls

PROMPTS = ["I liked Shutter Island.","Recommend action movies after 2010.",
           "Show me something similar to Interstellar.","Suggest a comedy movie.",
           "No horror movies.","Help me discover something different."]


def send(text):
    with st.spinner("Checking your preferences and the catalog..."):
        answer = S.api.send_chat_message(S.current["session_id"],text)
    update(answer,text)
    st.rerun()


def ranked(rows,scope):
    grid(rows[:2],scope,cols=2)
    if len(rows)>2:
        with st.expander(f"See the remaining {len(rows)-2} picks"):
            grid(rows[2:],scope+"tail",cols=2)


def render():
    st.title("AI Movie Assistant")
    if S.health["conversation_provider"].startswith("rule_based"):
        st.caption("Offline assistant · Ask for genres, years or similar films. Cast and streaming data are unavailable.")
    summary()
    remove_controls()
    if st.button("Reset conversation"):
        reset()
    with st.chat_message("assistant"):
        st.write("Hi! I'm CineMind AI. Tell me about a movie you love, a genre you enjoy, or what you're in the mood to watch.")
        if S.get("ask_movie"):
            m = S.ask_movie
            st.text(f"{m['title']} · {', '.join(m['genres'])} · {m['training_count']} training ratings")
            if st.button("Find movies like this"):
                recommend("AI Movie Assistant",similar_to=m["movieId"],model="auto")
        with st.expander("Try a prompt",expanded=not S.dialog):
            for i,prompt in enumerate(PROMPTS):
                if st.button(prompt,key="prompt"+str(i),width="stretch"):
                    send(prompt)
    live = S.current["recommendations"]
    for j,(message,reply) in enumerate(S.dialog):
        with st.chat_message("user"):
            st.text(message)
        with st.chat_message("assistant"):
            st.text(reply["message"])
            if j==len(S.dialog)-1:
                for n,title in enumerate(reply["clarification_options"],1):
                    if st.button(f"{n}. {title}",key="choice"+str(n)):
                        send(str(n))
            if reply["recommendations"]:
                if j==len(S.dialog)-1 and live==reply["recommendations"]:
                    ranked(live,"chat")
                    live = []
                else:
                    with st.expander("Original list and reasons"):
                        for r in reply["recommendations"]:
                            st.text(f"{r['rank']}. {r['title']} - {r['explanation']}")
    if live:
        st.subheader("Current list")
        ranked(live,"current")
    request = st.chat_input("Tell me what you want to watch",max_chars=1200)
    if request:
        send(request)
