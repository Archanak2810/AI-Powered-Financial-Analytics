"""
TAB 1: Executive Financial Overview
High-level financial performance summary, core KPI cards, growth trends,
and Standalone vs Consolidated comparison.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import render_kpi_card, format_plotly_chart, get_active_theme
from src.analytics.ratios import RatioEngine
from src.analytics.segment_analysis import SegmentConsolidationEngine


def render_tab1_executive_overview(loader, basis, selected_fy):
    cfg = get_active_theme()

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

    # Current year figures
    curr_rev = piv_is.loc[selected_fy, "IS_REVENUE_OPS"]
    curr_ebitda = piv_is.loc[selected_fy, "IS_EBITDA"]
    curr_ebit = piv_is.loc[selected_fy, "IS_EBIT"]
    curr_pbt = piv_is.loc[selected_fy, "IS_PBT"]
    curr_pat = piv_is.loc[selected_fy, "IS_PAT"]
    curr_cfo = piv_cf.loc[selected_fy, "CF_NET_OPERATING"]

    r_target_r = ratios_df[ratios_df["Fiscal Year"] == selected_fy].iloc[0]

    def calc_delta(curr, prev):
        if prev and prev != 0:
            return ((curr - prev) / abs(prev)) * 100
        return None

    rev_delta = calc_delta(curr_rev, piv_is.loc[prev_fy, "IS_REVENUE_OPS"]) if prev_fy else None
    ebitda_delta = calc_delta(curr_ebitda, piv_is.loc[prev_fy, "IS_EBITDA"]) if prev_fy else None
    ebit_delta = calc_delta(curr_ebit, piv_is.loc[prev_fy, "IS_EBIT"]) if prev_fy else None
    pbt_delta = calc_delta(curr_pbt, piv_is.loc[prev_fy, "IS_PBT"]) if prev_fy else None
    pat_delta = calc_delta(curr_pat, piv_is.loc[prev_fy, "IS_PAT"]) if prev_fy else None
    cfo_delta = calc_delta(curr_cfo, piv_cf.loc[prev_fy, "CF_NET_OPERATING"]) if prev_fy else None

    # 1. Eleven Primary KPI Cards
    st.markdown("#### Key Executive Performance Indicators")
    r1_1, r1_2, r1_3, r1_4 = st.columns(4)
    with r1_1:
        render_kpi_card("Revenue from Operations", curr_rev, delta=rev_delta)
    with r1_2:
        render_kpi_card("EBITDA", curr_ebitda, delta=ebitda_delta)
    with r1_3:
        render_kpi_card("EBIT", curr_ebit, delta=ebit_delta)
    with r1_4:
        render_kpi_card("Profit Before Tax (PBT)", curr_pbt, delta=pbt_delta)

    r2_1, r2_2, r2_3, r2_4 = st.columns(4)
    with r2_1:
        render_kpi_card("Profit After Tax (PAT)", curr_pat, delta=pat_delta)
    with r2_2:
        render_kpi_card("Operating Cash Flow (CFO)", curr_cfo, delta=cfo_delta)
    with r2_3:
        render_kpi_card("Net Profit Margin", f"{r_target_r['NET_PROFIT_MARGIN']:.2f}%", subtext="Margin", is_currency=False)
    with r2_4:
        render_kpi_card("EBITDA Margin", f"{r_target_r['EBITDA_MARGIN']:.2f}%", subtext="Margin", is_currency=False)

    r3_1, r3_2, r3_3 = st.columns(3)
    with r3_1:
        render_kpi_card("Return on Equity (ROE)", f"{r_target_r['RETURN_ON_EQUITY']:.2f}%", subtext="Shareholder Return", is_currency=False)
    with r3_2:
        render_kpi_card("Return on Capital Employed (ROCE)", f"{r_target_r['RETURN_ON_CAPITAL_EMPLOYED']:.2f}%", subtext="Operating Efficiency", is_currency=False)
    with r3_3:
        render_kpi_card("Debt-to-Equity Ratio", f"{r_target_r['DEBT_TO_EQUITY']:.2f}x", subtext="Financial Leverage", is_currency=False)

    st.markdown("---")

    # 2. Visualisations: 5-Year Trends & Growth Rates
    c_chart1, c_chart2 = st.columns(2)

    with c_chart1:
        st.markdown("#### 5-Year Revenue & Profitability Trajectory (₹ Crore)")
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Bar(
            x=years,
            y=[piv_is.loc[y, "IS_REVENUE_OPS"] for y in years],
            name="Revenue from Operations",
            marker_color=cfg["accent_primary"],
            text=[f"₹{piv_is.loc[y, 'IS_REVENUE_OPS']:.0f}" for y in years],
            textposition="auto"
        ))
        fig_trend.add_trace(go.Scatter(
            x=years,
            y=[piv_is.loc[y, "IS_EBITDA"] for y in years],
            name="EBITDA",
            mode="lines+markers",
            line={"color": cfg["accent_gold"], "width": 2.5}
        ))
        fig_trend.add_trace(go.Scatter(
            x=years,
            y=[piv_is.loc[y, "IS_PAT"] for y in years],
            name="PAT",
            mode="lines+markers",
            line={"color": cfg["success"], "width": 2.5}
        ))
        format_plotly_chart(fig_trend, "Top-Line vs Operational & Net Profits")
        st.plotly_chart(fig_trend, use_container_width=True)

    with c_chart2:
        st.markdown("#### YoY Revenue vs Profit Growth Dynamics (%)")
        growth_rev = [0.0]
        growth_pat = [0.0]
        for i in range(1, len(years)):
            growth_rev.append(calc_delta(piv_is.loc[years[i], "IS_REVENUE_OPS"], piv_is.loc[years[i-1], "IS_REVENUE_OPS"]))
            growth_pat.append(calc_delta(piv_is.loc[years[i], "IS_PAT"], piv_is.loc[years[i-1], "IS_PAT"]))

        fig_growth = go.Figure()
        fig_growth.add_trace(go.Scatter(
            x=years[1:], y=growth_rev[1:], name="Revenue YoY Growth %",
            mode="lines+markers", line={"color": cfg["accent_primary"], "width": 2.5}
        ))
        fig_growth.add_trace(go.Scatter(
            x=years[1:], y=growth_pat[1:], name="PAT YoY Growth %",
            mode="lines+markers", line={"color": cfg["success"], "width": 2.5}
        ))
        format_plotly_chart(fig_growth, "Annualized Growth Momentum (%)")
        st.plotly_chart(fig_growth, use_container_width=True)

    st.markdown("---")

    # 3. Standalone vs Consolidated Comparison Component
    st.markdown("#### Standalone vs Consolidated Comparison")
    sc_eng = SegmentConsolidationEngine(loader)
    comp_df = sc_eng.get_standalone_vs_consolidated()
    
    col_c1, col_c2 = st.columns([1, 1])
    with col_c1:
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["Revenue (Standalone)"], name="Standalone Revenue", marker_color=cfg["accent_primary"]))
        fig_comp.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["Revenue Uplift"], name="Subsidiary Contribution", marker_color=cfg["accent_gold"]))
        fig_comp.update_layout(barmode="stack")
        format_plotly_chart(fig_comp, "Consolidated Revenue Breakdown (₹ Crore)")
        st.plotly_chart(fig_comp, use_container_width=True)

    with col_c2:
        fig_pat_comp = go.Figure()
        fig_pat_comp.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["PAT (Standalone)"], name="Standalone PAT", marker_color=cfg["accent_primary"]))
        fig_pat_comp.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["PAT Uplift"], name="Subsidiary PAT Contribution", marker_color=cfg["success"]))
        fig_pat_comp.update_layout(barmode="stack")
        format_plotly_chart(fig_pat_comp, "Consolidated PAT Breakdown (₹ Crore)")
        st.plotly_chart(fig_pat_comp, use_container_width=True)

    # 4. Multi-Year Executive Scorecard Table
    st.markdown("#### Multi-Year Financial Performance Summary Scorecard")
    scorecard_data = []
    for y in years:
        row_is = piv_is.loc[y]
        row_bs = piv_bs.loc[y]
        row_cf = piv_cf.loc[y]
        row_r = ratios_df[ratios_df["Fiscal Year"] == y].iloc[0]

        scorecard_data.append({
            "Fiscal Year": y,
            "Revenue (₹ Cr)": f"{row_is['IS_REVENUE_OPS']:,.2f}",
            "EBITDA (₹ Cr)": f"{row_is['IS_EBITDA']:,.2f}",
            "EBIT (₹ Cr)": f"{row_is['IS_EBIT']:,.2f}",
            "PBT (₹ Cr)": f"{row_is['IS_PBT']:,.2f}",
            "PAT (₹ Cr)": f"{row_is['IS_PAT']:,.2f}",
            "Operating Cash Flow (₹ Cr)": f"{row_cf['CF_NET_OPERATING']:,.2f}",
            "Total Assets (₹ Cr)": f"{row_bs['BS_TOTAL_ASSETS']:,.2f}",
            "Total Equity (₹ Cr)": f"{row_bs['BS_EQUITY']:,.2f}",
            "Net Profit Margin": f"{row_r['NET_PROFIT_MARGIN']:.2f}%",
            "ROE": f"{row_r['RETURN_ON_EQUITY']:.2f}%",
            "Debt/Equity": f"{row_r['DEBT_TO_EQUITY']:.2f}x"
        })

    st.dataframe(pd.DataFrame(scorecard_data), hide_index=True, use_container_width=True)
