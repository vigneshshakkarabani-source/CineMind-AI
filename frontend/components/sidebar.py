from html import escape
import streamlit as st
from .state import PAGES,S,go,reset
from .profile_selector import profile
from .filter_panel import summary


def render():
    with st.sidebar:
        st.html('<div class="wordmark"><span class="logo"></span><span>'+escape(S.health["app_name"])+'</span></div>')
        st.caption("Discover movies that understand your taste.")
        st.html('<div class="online">Connected locally</div>')
        with st.container(key="navigation"):
            for page,icon in zip(PAGES,["home","explore","auto_awesome","movie","favorite","bar_chart","info"]):
                if st.button(page,type="primary" if page==S.page else "secondary",
                             width="stretch",icon=f":material/{icon}:"):
                    go(page)
        profile()
        st.html('<div class="eyebrow">Active filters</div>')
        summary()
        if st.button("Reset session",icon=":material/restart_alt:",width="stretch"):
            reset()
        st.caption("Version "+S.health["version"]+" · "+S.health["conversation_provider"])
