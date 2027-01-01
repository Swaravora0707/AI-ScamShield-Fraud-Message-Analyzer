import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from modules.settings_page import render_theme_header
from database.db_manager import get_all_scans

def render_dashboard():
    render_theme_header("Home / **Dashboard**", ":material/dashboard: Dashboard")
   

    # SQLite ડેટાબેઝમાંથી લાઈવ ડેટા મેળવો
    rows = get_all_scans()
    total_scans = len(rows)
    safe_scans = sum(1 for r in rows if r[2] == "SAFE")
    scam_scans = sum(1 for r in rows if r[2] == "SCAM")
    recent_rows = [(r[8], r[1], r[3], r[2]) for r in rows[:5]]

    # --- 1. TOP 3 KPI METRIC CARDS ---
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown(":material/analytics: **Total Messages Scanned**")
            st.metric(label="Total", value=str(total_scans), label_visibility="collapsed")

    with col2:
        with st.container(border=True):
            st.markdown(":material/verified_user: **Safe Messages**")
            st.metric(label="Safe", value=str(safe_scans), label_visibility="collapsed")

    with col3:
        with st.container(border=True):
            st.markdown(":material/gpp_maybe: **Scam Detected**")
            st.metric(label="Scam", value=str(scam_scans), label_visibility="collapsed")

    # --- 2. MIDDLE ROW: CHARTS ---
    chart_col1, chart_col2 = st.columns([1.4, 1])

    with chart_col1:
        with st.container(border=True):
            st.markdown("**:material/bar_chart: Safe vs. Scam Message Distribution**")
        

            fig_bar = go.Figure(data=[
                go.Bar(name='Safe', x=['Safe', 'Scam'], y=[safe_scans, scam_scans], marker_color=['#2563EB', '#EF4444'])
            ])
            fig_bar.update_layout(
                height=185,
                margin=dict(l=10, r=10, t=10, b=10),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                showlegend=False
            )
            st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})

        with chart_col2:
            with st.container(border=True):
                st.markdown("**:material/donut_large: Risk Severity Breakdown**")

            high_risk = 0
            mod_risk = 0
            low_risk = 0

            for r in rows:
                score = r[3]
                if score >= 82:
                    high_risk += 1
                elif score >= 40:
                    mod_risk += 1
                else:
                    low_risk += 1

            values = [low_risk, mod_risk, high_risk] if total_scans > 0 else [1, 0, 0]
            colors = ['#2563EB', '#F59E0B', '#EF4444'] if total_scans > 0 else ['#E2E8F0', '#E2E8F0', '#E2E8F0']

            fig_donut = go.Figure(data=[go.Pie(
                labels=['Low Risk', 'Moderate Risk', 'High Risk'],
                values=values,
                hole=0.65,
                marker_colors=colors,
                textinfo='none'
            )])
            fig_donut.update_layout(
                height=185,
                margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor='rgba(0,0,0,0)',
                showlegend=(total_scans > 0),
                annotations=[dict(text=f"{total_scans}<br>Total", x=0.5, y=0.5, font_size=16, showarrow=False)]
            )
            st.plotly_chart(fig_donut, use_container_width=True, config={'displayModeBar': False})


    # --- 3. BOTTOM ROW: RECENT SCAN ACTIVITY TABLE ---
    with st.container(border=True):
        st.markdown("**:material/history: Recent Scan Activity**")
        st.caption("Latest incoming SMS evaluations")

        if len(recent_rows) == 0:
            st.info("No messages scanned yet. Go to **SMS Analyzer** to scan your first message.", icon=":material/info:")
        else:
            table_data = []
            for row in recent_rows:
                table_data.append({
                    "Timestamp": row[0],
                    "SMS Message Preview": row[1][:60] + ("..." if len(row[1]) > 60 else ""),
                    "Risk Score": row[2],
                    "Status": row[3]
                })

            df = pd.DataFrame(table_data)
            st.dataframe(
                df,
                column_config={
                    "Risk Score": st.column_config.ProgressColumn(
                        "Risk Score", format="%d%%", min_value=0, max_value=100
                    ),
                },
                hide_index=True,
                use_container_width=True
            )
