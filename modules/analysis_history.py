import streamlit as st
import pandas as pd
from modules.settings_page import render_theme_header
from database.db_manager import get_all_scans, clear_all_history

def render_analysis_history():
    # 1. Page Header 
    render_theme_header(
        "Home / **Analysis History**",
        ":material/history: Analysis History "
    )
    st.caption("Complete log of all evaluated SMS messages stored in local SQLite database")
    st.write("")

    # 2. SQLite Database Live Data
    # Table Columns: (id, message_text, prediction, risk_score, confidence, keywords, explanation, safety_tip, created_at)
    rows = get_all_scans()

    with st.container(border=True):
        if len(rows) == 0:
            st.info("No scan history found. Go to **SMS Analyzer** to scan your first SMS.", icon=":material/info:")
        else:
            # Search & Filter 
            col1, col2 = st.columns([2, 1])
            with col1:
                search_text = st.text_input("Search SMS text:", placeholder="Type keyword to filter...")
            with col2:
                status_filter = st.selectbox("Filter by Status:", ["All", "SCAM", "SAFE"])

            # ડેટાને ટેબલ માટે ગોઠવો
            data = []
            for r in rows:
                msg = r[1]
                pred = r[2]
                score = r[3]
                keywords = r[5]
                time = r[8]

                # Filter લાગુ કરો
                if status_filter != "All" and pred != status_filter:
                    continue
                if search_text and search_text.lower() not in msg.lower():
                    continue

                data.append({
                    "ID": r[0],
                    "Timestamp": time,
                    "SMS Message": msg,
                    "Prediction": pred,
                    "Risk Score": f"{score}%",
                    "Trigger Keywords": keywords
                })

            if len(data) == 0:
                st.warning("No matching records found.", icon=":material/search_off:")
            else:
                df = pd.DataFrame(data)
            
            st.table(df.set_index("ID"))

            st.write("")
            if st.button("Clear All History", icon=":material/delete:", type="primary"):
                    clear_all_history()
                    st.rerun()
