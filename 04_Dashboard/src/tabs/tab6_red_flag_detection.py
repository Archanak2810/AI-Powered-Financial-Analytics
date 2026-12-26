"""
TAB 6: Financial Red Flag Detection
Rule-driven screening matrix aligned with red_flag_analysis.red_flag_rules and
03_KPI_Queries/red_flag_detection.sql.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.ui_theme import format_plotly_chart, render_kpi_card, get_active_theme
from src.analytics.red_flags import RedFlagEngine


def render_tab6_red_flag_detection(loader, basis, selected_fy):
    cfg = get_active_theme()

    st.markdown("### 6. Financial Red Flag & Risk Screening")
    st.caption(
        f"Rule-driven screening engine evaluating **Apex Mobility & Engineering Ltd.** under **{basis}** reporting for **{selected_fy}**. "
        f"Note: A threshold breach is an **investigation indicator**, not proof of misstatement, fraud, or misconduct."
    )

    engine = RedFlagEngine(loader)
    summary, flags_df = engine.get_summary_risk_metrics(fiscal_year=selected_fy, basis=basis)

    if flags_df.empty:
        st.warning("Insufficient Data to evaluate screening rules for the selected period.")
        return

    rating = summary["Overall Rating"]
    if rating == "LOW SCREENING FLAGS":
        st.success(f"**SCREENING STATUS: {rating}** — Triggered indicators are within low-priority monitoring bounds.")
    elif rating == "MODERATE WATCHLIST":
        st.warning(f"**SCREENING STATUS: {rating}** — Specific operational or working-capital thresholds crossed; targeted review recommended.")
    else:
        st.error(f"**SCREENING STATUS: {rating}** — Multiple high-severity threshold breaches detected requiring priority investigation.")

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card("Rules Evaluated", f"{summary['Total Rules']} Checks", subtext="DB + Supplemental", is_currency=False)
    with k2:
        render_kpi_card("Triggered Flags", f"{summary['Triggered Count']}", subtext="Threshold Breached", is_currency=False)
    with k3:
        render_kpi_card("High Severity", f"{summary['High Count']}", subtext="Priority Review", is_currency=False)
    with k4:
        render_kpi_card("Medium Severity", f"{summary['Medium Count']}", subtext="Watchlist", is_currency=False)
    with k5:
        render_kpi_card("Insufficient Data", f"{summary['Insufficient Data Count']}", subtext="Unavailable Subledgers", is_currency=False)

    st.markdown("---")

    st.markdown("#### Historical Screening Trends & Category Distribution")
    c_trend, c_pie = st.columns([3, 2])

    with c_trend:
        trend_df = engine.get_5year_red_flag_trend(basis=basis)
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Bar(x=trend_df["Fiscal Year"], y=trend_df["High Severity"], name="HIGH", marker_color=cfg["danger"]))
        fig_trend.add_trace(go.Bar(x=trend_df["Fiscal Year"], y=trend_df["Medium Severity"], name="MEDIUM", marker_color=cfg["warning"]))
        fig_trend.add_trace(go.Bar(x=trend_df["Fiscal Year"], y=trend_df["Low Severity"], name="LOW", marker_color=cfg["accent_primary"]))
        fig_trend.update_layout(barmode="stack", yaxis_title="Triggered Rule Count")
        st.plotly_chart(format_plotly_chart(fig_trend, "5-Year Triggered Screening Flags by Severity"), use_container_width=True)

    with c_pie:
        trig_df = flags_df[flags_df["Triggered"] == True]
        if not trig_df.empty:
            cat_counts = trig_df["Risk Category"].value_counts().reset_index()
            cat_counts.columns = ["Category", "Count"]
            fig_cat = px.pie(
                cat_counts, names="Category", values="Count",
                color_discrete_sequence=[cfg["accent_primary"], cfg["warning"], cfg["danger"], cfg["accent_gold"]],
                hole=0.45
            )
            fig_cat.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(format_plotly_chart(fig_cat, f"Triggered Indicators by Category ({selected_fy})"), use_container_width=True)
        else:
            st.info(f"No quantitative threshold breaches triggered for {selected_fy} ({basis}).")

    st.markdown("---")
    st.markdown("#### Rule-by-Rule Screening Matrix")

    f1, f2, f3 = st.columns([2, 2, 1])
    with f1:
        cats = ["All Categories"] + sorted(flags_df["Risk Category"].unique().tolist())
        sel_cat = st.selectbox("Filter by Risk Category:", cats, key="rf_cat")
    with f2:
        sevs = ["All Severities", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"]
        sel_sev = st.selectbox("Filter by Severity:", sevs, key="rf_sev")
    with f3:
        only_trig = st.checkbox("Triggered Only", value=False, key="rf_trig")

    disp = flags_df.copy()
    if sel_cat != "All Categories":
        disp = disp[disp["Risk Category"] == sel_cat]
    if sel_sev != "All Severities":
        disp = disp[disp["Severity"] == sel_sev]
    if only_trig:
        disp = disp[disp["Triggered"] == True]

    cols_show = [
        "Rule ID", "Risk Category", "Rule Name", "Actual Value", "Condition",
        "Severity", "Status", "Explanation", "Recommended Investigation"
    ]
    disp_clean = disp[cols_show].copy()
    disp_clean["Actual Value"] = disp_clean["Actual Value"].apply(
        lambda v: "Insufficient Data" if pd.isna(v) else str(v)
    )
    st.dataframe(disp_clean, hide_index=True, use_container_width=True)
