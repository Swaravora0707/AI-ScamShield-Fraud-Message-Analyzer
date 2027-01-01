import streamlit as st
import os
from database.db_manager import clear_all_history

def set_streamlit_theme(theme_type):
    os.makedirs(".streamlit", exist_ok=True)
    if theme_type == "light":
        config = '[theme]\nbase="light"\nprimaryColor="#2563EB"\nsecondaryBackgroundColor="#EFF6FF"\nbaseFontSize=15\n'
    else:
        config = '[theme]\nbase="dark"\nprimaryColor="#2563EB"\nbaseFontSize=15\n'
    with open(".streamlit/config.toml", "w", encoding="utf-8") as f:
        f.write(config)
    st._config.set_option("theme.base", theme_type)
    st.session_state.theme = theme_type

def render_theme_header(breadcrumb_text, title_text):
    if "theme" not in st.session_state:
        st.session_state.theme = "light"

    head_col1, head_col2 = st.columns([8, 1])
    with head_col1:
        st.caption(breadcrumb_text)
        st.title(title_text, anchor=False)
    with head_col2:
        st.write("")
        if st.session_state.theme == "light":
            if st.button("", icon=":material/dark_mode:", help="Switch to Dark Mode", use_container_width=True):
                set_streamlit_theme("dark")
                st.rerun()
        else:
            if st.button("", icon=":material/light_mode:", help="Switch to Light Mode", use_container_width=True):
                set_streamlit_theme("light")
                st.rerun()

def render_settings():
    render_theme_header("Home / **Settings**", ":material/settings: Settings")
    st.write("")

    with st.container(border=True):
        st.markdown("**:material/palette: Theme Preferences**")
        st.caption("Select your preferred application appearance")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Light Mode", icon=":material/light_mode:", use_container_width=True):
                set_streamlit_theme("light")
                st.rerun()
        with col2:
            if st.button("Dark Mode", icon=":material/dark_mode:", use_container_width=True):
                set_streamlit_theme("dark")
                st.rerun()

    with st.container(border=True):
        st.markdown("**:material/database: Database & History Management**")
        st.caption("Delete all saved SMS scan records from local SQLite database")
        if st.button("Clear All Scan History", icon=":material/delete:", type="primary"):
            clear_all_history()
            st.success("All scan history cleared! Dashboard reset to 0.", icon=":material/check_circle:")
