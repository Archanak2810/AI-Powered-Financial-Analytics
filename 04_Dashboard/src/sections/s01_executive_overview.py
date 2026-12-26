"""
Section 1: Executive Financial Overview
Provides executive KPI cards, 5-year growth trajectory, and institutional financial summary.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import render_kpi_card, format_plotly_chart, THEME
from src.analytics.ratios import RatioEngine
from src.analytics.growth_cagr import GrowthEngine


def render_executive_overview(loader, basis, selected_fy):
    st.markdown("### 1. Executive Financial Overview")
    st.markdown(
        f"Institutional financial performance summary for **Apex Mobility & Engineering Ltd.** "
        f"reporting under **{basis}** basis for **{selected_fy}**."
    )

    # 1. Fetch Statements & Ratios
    is_df = loader.get_income_statement(basis=basis)
    bs_df = loader.get_balance_sheet(basis=basis)
    cf_df = loader.get_cash_flow(basis=basis)
    ratio_eng = RatioEngine(loader)
    ratios_df = ratio_eng.get_all_ratios(basis=basis)

    piv_is = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    piv_bs = bs_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    piv_cf = cf_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

    years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    curr_idx = years.index(selected_fy) if selected_fy in years else -1
    prev_fy = years[curr_idx - 1] if curr_idx > 0 else None

    # Current metrics
    curr_rev = piv_is.loc[selected_fy, "IS_REVENUE_OPS"]
    curr_ebitda = piv_is.loc[selected_fy, "IS_EBITDA"]
    curr_pat = piv_is.loc[selected_fy, "IS_PAT"]
    curr_cfo = piv_cf.loc[selected_fy, "CF_NET_OPERATING"]
    curr_assets = piv_bs.loc[selected_fy, "BS_TOTAL_ASSETS"]
    curr_equity = piv_bs.loc[selected_fy, "BS_EQUITY"]

    # Deltas
    def calc_delta(curr, prev):
        if prev and prev != 0:
            return ((curr - prev) / abs(prev)) * 100
        return None

    rev_delta = calc_delta(curr_rev, piv_is.loc[prev_fy, "IS_REVENUE_OPS"]) if prev_fy else None
    ebitda_delta = calc_delta(curr_ebitda, piv_is.loc[prev_fy, "IS_EBITDA"]) if prev_fy else None
    pat_delta = calc_delta(curr_pat, piv_is.loc[prev_fy, "IS_PAT"]) if prev_fy else None
    cfo_delta = calc_delta(curr_cfo, piv_cf.loc[prev_fy, "CF_NET_OPERATING"]) if prev_fy else None

    # Ratio row
    r_row = ratios_df[ratios_df["Fiscal Year"] == selected_fy].iloc[0]

    # Render KPI Cards Row 1
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Revenue from Operations", curr_rev, delta=rev_delta)
    with c2:
        render_kpi_card("EBITDA", curr_ebitda, delta=ebitda_delta)
    with c3:
        render_kpi_card("Profit After Tax (PAT)", curr_pat, delta=pat_delta)
    with c4:
        render_kpi_card("Operating Cash Flow (CFO)", curr_cfo, delta=cfo_delta)

    # Render KPI Cards Row 2
    c5, c6, c7, c8 = st.columns(4)
    with c5:
        render_kpi_card("Net Profit Margin", f"{r_row['NET_PROFIT_MARGIN']:.2f}%", subtext="Margin", is_currency=False)
    with c6:
        render_kpi_card("Return on Equity (ROE)", f"{r_row['RETURN_ON_EQUITY']:.2f}%", subtext="Annualised", is_currency=False)
    with c7:
        render_kpi_card("Return on Capital (ROCE)", f"{r_row['RETURN_ON_CAPITAL_EMPLOYED']:.2f}%", subtext="Pre-tax ROCE", is_currency=False)
    with c8:
        render_kpi_card("Debt-to-Equity", f"{r_row['DEBT_TO_EQUITY']:.2f}x", subtext="Solvency", is_currency=False)

    st.markdown("---")

    # Interactive Trend Visualisations
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=years,
            y=[piv_is.loc[y, "IS_REVENUE_OPS"] for y in years],
            name="Revenue from Operations",
            marker_color=THEME["primary"],
            text=[f"₹{piv_is.loc[y, 'IS_REVENUE_OPS']:.0f}" for y in years],
            textposition="auto"
        ))
        fig1.add_trace(go.Scatter(
            x=years,
            y=[piv_is.loc[y, "IS_PAT"] for y in years],
            name="Profit After Tax (PAT)",
            mode="lines+markers",
            line={"color": THEME["success"], "width": 3},
            marker={"size": 8}
        ))
        format_plotly_chart(fig1, "5-Year Revenue & Net Profit Trajectory (₹ Crore)")
        st.plotly_chart(fig1, use_container_width=True)

    with col_chart2:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=years,
            y=[ratios_df[ratios_df["Fiscal Year"] == y]["GROSS_PROFIT_MARGIN"].values[0] for y in years],
            name="Gross Margin %",
            mode="lines+markers",
            line={"color": THEME["secondary"], "width": 2.5}
        ))
        fig2.add_trace(go.Scatter(
            x=years,
            y=[ratios_df[ratios_df["Fiscal Year"] == y]["EBITDA_MARGIN"].values[0] for y in years],
            name="EBITDA Margin %",
            mode="lines+markers",
            line={"color": THEME["accent"], "width": 2.5}
        ))
        fig2.add_trace(go.Scatter(
            x=years,
            y=[ratios_df[ratios_df["Fiscal Year"] == y]["NET_PROFIT_MARGIN"].values[0] for y in years],
            name="Net Margin %",
            mode="lines+markers",
            line={"color": THEME["primary"], "width": 2.5}
        ))
        format_plotly_chart(fig2, "Profitability Margin Expansion Trajectory (%)")
        st.plotly_chart(fig2, use_container_width=True)

    # Multi-Year Executive Scorecard Table
    st.markdown("#### Multi-Year Executive Financial Scorecard")
    scorecard_data = []
    for y in years:
        row_is = piv_is.loc[y]
        row_bs = piv_bs.loc[y]
        row_cf = piv_cf.loc[y]
        row_r = ratios_df[ratios_df["Fiscal Year"] == y].iloc[0]

        scorecard_data.append({
            "Fiscal Year": y,
            "Revenue (₹ Cr)": f"{row_is['IS_REVENUE_OPS']:,.2f}",
            "Gross Profit (₹ Cr)": f"{row_is['IS_GROSS_PROFIT']:,.2f}",
            "EBITDA (₹ Cr)": f"{row_is['IS_EBITDA']:,.2f}",
            "PAT (₹ Cr)": f"{row_is['IS_PAT']:,.2f}",
            "Operating Cash Flow (₹ Cr)": f"{row_cf['CF_NET_OPERATING']:,.2f}",
            "Total Assets (₹ Cr)": f"{row_bs['BS_TOTAL_ASSETS']:,.2f}",
            "Net Worth / Equity (₹ Cr)": f"{row_bs['BS_EQUITY']:,.2f}",
            "EBITDA Margin": f"{row_r['EBITDA_MARGIN']:.2f}%",
            "Net Margin": f"{row_r['NET_PROFIT_MARGIN']:.2f}%",
            "ROE": f"{row_r['RETURN_ON_EQUITY']:.2f}%",
            "D/E Ratio": f"{row_r['DEBT_TO_EQUITY']:.2f}x"
        })

    st.dataframe(pd.DataFrame(scorecard_data), hide_index=True, use_container_width=True)
