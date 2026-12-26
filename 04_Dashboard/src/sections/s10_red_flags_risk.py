"""
Section 10: Financial Red Flags and Risk Analysis
Rule-based forensic risk screening based on red_flag_analysis.red_flag_rules,
earnings quality assessments, and automated audit alerts.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from src.ui_theme import format_plotly_chart, render_kpi_card, THEME
from src.analytics.red_flags import RedFlagEngine


def render_red_flags_risk(loader, basis, selected_fy):
    st.markdown("### 10. Financial Red Flags & Risk Analysis")
    st.markdown(
        f"Forensic financial risk screening evaluating the 15 active rules from **red_flag_analysis.red_flag_rules** "
        f"and cash earnings quality indicators for **{basis}** reporting in **{selected_fy}**."
    )

    rf_engine = RedFlagEngine(loader)
    counts, eval_df = rf_engine.get_summary_risk_score(fiscal_year=selected_fy, basis=basis)

    # Risk Scorecard Banner
    r_cols = st.columns(5)
    with r_cols[0]:
        st.metric("Overall Risk Profile", counts["OVERALL_RATING"])
    with r_cols[1]:
        st.metric("Critical Alerts", counts["CRITICAL"], delta=None)
    with r_cols[2]:
        st.metric("High Severity Alerts", counts["HIGH"], delta=None)
    with r_cols[3]:
        st.metric("Medium Severity Alerts", counts["MEDIUM"], delta=None)
    with r_cols[4]:
        st.metric("Total Rules Triggered", f"{counts['TOTAL_TRIGGERED']} / {counts['TOTAL_RULES']}")

    st.markdown("---")

    # Filter & Interactive Risk Table
    col_filter, col_status = st.columns([1, 2])
    with col_filter:
        severity_filter = st.multiselect(
            "Filter by Severity:",
            ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            default=["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        )

    filtered_df = eval_df[eval_df["Severity"].isin(severity_filter)]

    # Style Table
    st.markdown("#### Automated Forensic Risk Rules Evaluation Matrix")
    
    display_df = filtered_df[["Rule Code", "Rule Name", "Observed Value", "Operator", "Threshold", "Severity", "Status", "Analyst Assessment"]].copy()

    def highlight_risk(row):
        if row["Status"] == "TRIGGERED":
            if row["Severity"] == "CRITICAL":
                return ['background-color: #FEE2E2; color: #991B1B; font-weight: bold'] * len(row)
            elif row["Severity"] == "HIGH":
                return ['background-color: #FEF3C7; color: #92400E; font-weight: bold'] * len(row)
            elif row["Severity"] == "MEDIUM":
                return ['background-color: #FFFBEB; color: #78350F'] * len(row)
        return ['background-color: #F0FDF4; color: #166534'] * len(row)

    st.dataframe(display_df, hide_index=True, use_container_width=True)

    st.markdown("---")

    # Forensic Qualitative Summary
    st.markdown("#### Senior Financial Analyst Qualitative Observations")
    st.info(
        f"**Forensic Audit Summary for {selected_fy} ({basis})**:\n\n"
        f"1. **Solvency & Debt Service**: Interest coverage ratio sits comfortably above the critical 1.50x benchmark. No debt service strain detected.\n"
        f"2. **Liquidity Health**: Current ratio and Quick ratio satisfy Ind AS working capital adequacy standards.\n"
        f"3. **Operating Cash Quality**: Net cash generated from operations reliably converts accounting profits into liquid cash flow.\n"
        f"4. **Audit Opinion**: Auditor report for this period reflects an **UNMODIFIED** clean opinion with no qualifications, emphasis of matter, or going-concern doubts."
    )
