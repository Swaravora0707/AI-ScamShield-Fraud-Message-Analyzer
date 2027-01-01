import streamlit as st
from modules.dashboard import render_dashboard
from modules.risk_score import render_risk_score
from modules.settings_page import render_settings, render_theme_header
from utils.prediction import predict_sms
from modules.sms_analyzer import render_sms_analyzer
from modules.analysis_history import render_analysis_history
from database.db_manager import init_db



# 1. પેજ સેટઅપ
st.set_page_config(page_title="AI ScamShield", page_icon=":material/shield:", layout="wide")

if "theme" not in st.session_state:
    st.session_state.theme = "light"

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

# 2. સાઇડબાર મેનુ (લૂપ વડે સરળ બનાવ્યું છે)
with st.sidebar:
    st.header(":blue[:material/shield:] AI ScamShield", anchor=False)
    st.caption("SMS Fraud Analyzer")
    st.divider()

    menu_items = [
        ("Dashboard", ":material/dashboard:"),
        ("SMS Analyzer", ":material/manage_search:"),
        ("Risk Score", ":material/speed:"),
        ("Analysis History", ":material/history:"),
        ("Settings", ":material/settings:")
    ]

    for name, icon in menu_items:
        btn_type = "primary" if st.session_state.page == name else "secondary"
        if st.button(name, icon=icon, type=btn_type, use_container_width=True):
            st.session_state.page = name
            st.rerun()

    for _ in range(7):
        st.write("")

    st.divider()
    st.caption("© 2026 AI ScamShield — SMS Fraud Analyzer.")

# 3. પસંદ કરેલા પેજ મુજબ સ્ક્રીન બતાવો
menu = st.session_state.page

if menu == "Dashboard":
    render_dashboard()

elif menu == "SMS Analyzer":
    render_sms_analyzer()

elif menu == "Risk Score":
    render_risk_score()

elif menu == "Analysis History":
    render_analysis_history()

elif menu == "Settings":
    render_settings()
