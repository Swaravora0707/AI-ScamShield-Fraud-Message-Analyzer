import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from modules.settings_page import render_theme_header
from database.db_manager import get_all_scans

def render_risk_score():
    # 1. પેજ હેડર
    render_theme_header(
        "Home / **Risk Score**",
        ":material/speed: Risk Score"
    )
    st.caption("Overview of threat severity levels and detected scam patterns")
    st.write("")

    # 2. ડેટાબેઝમાંથી બધા રેકોર્ડ્સ લાવો
    # ટેબલ કોલમ: (id, message_text, prediction, risk_score, confidence, keywords, explanation, safety_tip, created_at)
    rows = get_all_scans()

    low_count = 0
    mod_count = 0
    high_count = 0
    high_risk_rows = []

    for r in rows:
        msg = r[1]
        score = r[3]
        time = r[8]

        if score >= 70:
            high_count += 1
            high_risk_rows.append({
                "Timestamp": time,
                "SMS Snippet": msg[:60] + ("..." if len(msg) > 60 else ""),
                "Risk Score": score,
                "Severity": "High Risk"
            })
        elif score >= 40:
            mod_count += 1
        else:
            low_count += 1

    total = len(rows)

    # 3. ઉપરના 3 KPI કાર્ડ્સ (0-39%, 40-69%, 70-100% વગર)
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("**:green[Low Risk]**")
            st.metric("Low Risk", f"{low_count} Messages", label_visibility="collapsed")
            pct = round((low_count / total) * 100, 1) if total > 0 else 0
            st.caption(f":material/check_circle: Safe / Legitimate • {pct}% of total")

    with col2:
        with st.container(border=True):
            st.markdown("**:orange[Moderate Risk]**")
            st.metric("Moderate Risk", f"{mod_count} Messages", label_visibility="collapsed")
            pct = round((mod_count / total) * 100, 1) if total > 0 else 0
            st.caption(f":material/warning: Review Advised • {pct}% of total")

    with col3:
        with st.container(border=True):
            st.markdown("**:red[High Risk]**")
            st.metric("High Risk", f"{high_count} Messages", label_visibility="collapsed")
            pct = round((high_count / total) * 100, 1) if total > 0 else 0
            st.caption(f":material/gpp_maybe: Critical Threat • {pct}% of total")

    # 4. વચ્ચેનો ચાર્ટ (ફક્ત Severity Distribution - Probability ચાર્ટ હટાવી દીધો છે)
    with st.container(border=True):
        st.markdown("#### :material/bar_chart: Severity Distribution Across Scanned SMS")
        fig = go.Figure(data=[go.Bar(
            x=["Low Risk", "Moderate Risk", "High Risk"],
            y=[low_count, mod_count, high_count],
            text=[low_count, mod_count, high_count],
            textposition="inside",
            marker_color=["#10B981", "#F59E0B", "#EF4444"]
        )])
        fig.update_layout(
            height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # 5. નીચેનું ટેબલ: High-Risk Flagged Messages
    with st.container(border=True):
        st.markdown("#### :material/flag: High-Risk Flagged Messages")
        if len(high_risk_rows) == 0:
            st.info("No High-Risk messages flagged yet.", icon=":material/info:")
        else:
            df = pd.DataFrame(high_risk_rows)
            st.dataframe(
                df,
                column_config={
                    "Risk Score": st.column_config.ProgressColumn(
                        "Risk Score", format="%d%%", min_value=0, max_value=100
                    )
                },
                hide_index=True,
                use_container_width=True
            )
