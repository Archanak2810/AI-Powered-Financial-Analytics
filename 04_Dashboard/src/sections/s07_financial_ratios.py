"""
Section 7: Financial Ratio Analysis
Comprehensive ratio dashboard across Profitability, Liquidity, Solvency, Efficiency,
and DuPont 3-stage ROE decomposition.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import format_plotly_chart, render_kpi_card, THEME
from src.analytics.ratios import RatioEngine


def render_financial_ratios(loader, basis, selected_fy):
    st.markdown("### 7. Financial Ratio Analysis & DuPont Decomposition")
    st.markdown(
        f"Institutional ratio analysis covering the 25 core metrics defined in **financial_master.metric_master** "
        f"and 3-stage DuPont decomposition for **{basis}** reporting."
    )

    ratio_eng = RatioEngine(loader)
    ratios_df = ratio_eng.get_all_ratios(basis=basis)

    r_target = ratios_df[ratios_df["Fiscal Year"] == selected_fy].iloc[0]

    # 1. DuPont 3-Stage Analysis Component
    st.markdown("#### DuPont 3-Stage ROE Decomposition")
    st.info(
        "DuPont Formula: **ROE = Net Profit Margin × Asset Turnover × Equity Multiplier**\n\n"
        "Measures how profitability, asset efficiency, and financial leverage combine to drive shareholder returns."
    )

    d1, d2, d3, d4 = st.columns(4)
    with d1:
        render_kpi_card("Net Profit Margin", f"{r_target['DUPONT_NET_MARGIN']:.2f}%", subtext="Operating Efficiency", is_currency=False)
    with d2:
        render_kpi_card("Asset Turnover", f"{r_target['DUPONT_ASSET_TURNOVER']:.2f}x", subtext="Asset Utilization", is_currency=False)
    with d3:
        render_kpi_card("Equity Multiplier", f"{r_target['DUPONT_EQUITY_MULTIPLIER']:.2f}x", subtext="Financial Leverage", is_currency=False)
    with d4:
        render_kpi_card("DuPont ROE", f"{r_target['DUPONT_CALCULATED_ROE']:.2f}%", subtext=f"Direct ROE: {r_target['RETURN_ON_EQUITY']:.2f}%", is_currency=False)

    # DuPont Multi-Year Trend Chart
    fig_dup = go.Figure()
    fig_dup.add_trace(go.Bar(x=ratios_df["Fiscal Year"], y=ratios_df["DUPONT_NET_MARGIN"], name="Net Margin %", marker_color=THEME["primary"]))
    fig_dup.add_trace(go.Bar(x=ratios_df["Fiscal Year"], y=ratios_df["DUPONT_ASSET_TURNOVER"] * 10, name="Asset Turnover (x10 for scale)", marker_color=THEME["secondary"]))
    fig_dup.add_trace(go.Bar(x=ratios_df["Fiscal Year"], y=ratios_df["DUPONT_EQUITY_MULTIPLIER"] * 5, name="Equity Multiplier (x5 for scale)", marker_color=THEME["accent"]))
    fig_dup.add_trace(go.Scatter(x=ratios_df["Fiscal Year"], y=ratios_df["DUPONT_CALCULATED_ROE"], name="Calculated ROE %", mode="lines+markers", line={"color": THEME["danger"], "width": 3}))
    format_plotly_chart(fig_dup, "5-Year DuPont Drivers Trajectory")
    st.plotly_chart(fig_dup, use_container_width=True)

    st.markdown("---")

    # 2. Ratio Categories Tabs
    tab_prof, tab_liq, tab_solv, tab_eff = st.tabs([
        "📈 Profitability Ratios", "💧 Liquidity Ratios", "⚖ Solvency & Leverage", "⚙ Efficiency & Turnover"
    ])

    with tab_prof:
        st.markdown("##### Profitability Ratios (% of Revenue / Equity)")
        prof_cols = ["Fiscal Year", "GROSS_PROFIT_MARGIN", "EBITDA_MARGIN", "OPERATING_MARGIN", "NET_PROFIT_MARGIN", "RETURN_ON_EQUITY", "RETURN_ON_CAPITAL_EMPLOYED", "RETURN_ON_ASSETS"]
        df_p = ratios_df[prof_cols].copy()
        for c in prof_cols[1:]:
            df_p[c] = df_p[c].apply(lambda x: f"{x:.2f}%")
        st.dataframe(df_p, hide_index=True, use_container_width=True)

    with tab_liq:
        st.markdown("##### Liquidity Ratios (Times)")
        liq_cols = ["Fiscal Year", "CURRENT_RATIO", "QUICK_RATIO", "CASH_RATIO"]
        df_l = ratios_df[liq_cols].copy()
        for c in liq_cols[1:]:
            df_l[c] = df_l[c].apply(lambda x: f"{x:.2f}x")
        st.dataframe(df_l, hide_index=True, use_container_width=True)

    with tab_solv:
        st.markdown("##### Solvency & Leverage Ratios")
        solv_cols = ["Fiscal Year", "DEBT_TO_EQUITY", "DEBT_TO_ASSETS", "FINANCIAL_LEVERAGE", "INTEREST_COVERAGE", "NET_DEBT_TO_EBITDA"]
        df_s = ratios_df[solv_cols].copy()
        df_s["DEBT_TO_EQUITY"] = df_s["DEBT_TO_EQUITY"].apply(lambda x: f"{x:.2f}x")
        df_s["DEBT_TO_ASSETS"] = df_s["DEBT_TO_ASSETS"].apply(lambda x: f"{x:.2f}")
        df_s["FINANCIAL_LEVERAGE"] = df_s["FINANCIAL_LEVERAGE"].apply(lambda x: f"{x:.2f}x")
        df_s["INTEREST_COVERAGE"] = df_s["INTEREST_COVERAGE"].apply(lambda x: f"{x:.2f}x")
        df_s["NET_DEBT_TO_EBITDA"] = df_s["NET_DEBT_TO_EBITDA"].apply(lambda x: f"{x:.2f}x")
        st.dataframe(df_s, hide_index=True, use_container_width=True)

    with tab_eff:
        st.markdown("##### Efficiency & Turnover Ratios")
        eff_cols = ["Fiscal Year", "INVENTORY_TURNOVER", "RECEIVABLE_TURNOVER", "PAYABLE_TURNOVER", "ASSET_TURNOVER", "WORKING_CAPITAL_TURNOVER", "INVENTORY_DAYS", "RECEIVABLE_DAYS", "PAYABLE_DAYS", "CASH_CONVERSION_CYCLE"]
        df_e = ratios_df[eff_cols].copy()
        st.dataframe(df_e, hide_index=True, use_container_width=True)
