"""
Section 5: Cash Flow Analysis
Cash generation, free cash flow (FCF), cash conversion, and bridge waterfall.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import format_plotly_chart, render_kpi_card, THEME


def render_cash_flow(loader, basis, selected_fy):
    st.markdown("### 5. Cash Flow Analysis")
    st.markdown(
        f"Audited Statement of Cash Flows, operating cash conversion, free cash flow generation, "
        f"and cash reconciliation bridge for **{basis}** reporting."
    )

    cf_df = loader.get_cash_flow(basis=basis)
    is_df = loader.get_income_statement(basis=basis)
    bs_df = loader.get_balance_sheet(basis=basis)

    piv_cf = cf_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    piv_is = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    piv_bs = bs_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

    years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    active_fys = [c for c in years if c in piv_cf.index]

    r_target_cf = piv_cf.loc[selected_fy]
    r_target_is = piv_is.loc[selected_fy]
    r_target_bs = piv_bs.loc[selected_fy]

    cfo = r_target_cf["CF_NET_OPERATING"]
    cfi = r_target_cf["CF_NET_INVESTING"]
    cff = r_target_cf["CF_NET_FINANCING"]
    net_change = r_target_cf["CF_NET_CHANGE_CASH"]
    op_cash = r_target_cf["CF_OPENING_CASH"]
    cl_cash = r_target_cf["CF_CLOSING_CASH"]
    bs_cash = r_target_bs["BS_CASH_EQUIV"]

    capex = abs(r_target_cf.get("CF_CAPEX", 0.0))
    fcf = cfo - capex
    pat = r_target_is["IS_PAT"]
    cash_conv = (cfo / pat) * 100 if pat > 0 else 0.0

    # Executive KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Operating Cash Flow (CFO)", cfo, subtext=f"Conv: {cash_conv:.1f}% of PAT")
    with k2:
        render_kpi_card("Investing Cash Flow (CFI)", cfi, subtext=f"Capex: ₹{capex:.2f} Cr")
    with k3:
        render_kpi_card("Financing Cash Flow (CFF)", cff, subtext="Debt & Equity Flows")
    with k4:
        render_kpi_card("Free Cash Flow (FCF)", fcf, subtext="CFO minus Capex")

    # Reconciliation Banner
    if abs(cl_cash - bs_cash) < 0.01:
        st.success(f"✓ Cash Reconciliation Verified: Closing Cash in Cash Flow (₹{cl_cash:,.2f} Cr) matches Balance Sheet Cash & Cash Equivalents (₹{bs_cash:,.2f} Cr) exactly.")
    else:
        st.error(f"⚠ Cash Mismatch: CF Closing ₹{cl_cash:,.2f} Cr vs BS Cash ₹{bs_cash:,.2f} Cr.")

    st.markdown("---")

    # Visualizations: 1. Cash Flow Waterfall & 2. 5-Year Activity Trends
    col_w, col_trend = st.columns(2)

    with col_w:
        st.markdown(f"#### Cash Flow Bridge ({selected_fy})")
        fig_bridge = go.Figure(go.Waterfall(
            name="Cash Bridge",
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "total"],
            x=["Opening Cash", "Operating (CFO)", "Investing (CFI)", "Financing (CFF)", "Closing Cash"],
            textposition="outside",
            text=[f"₹{op_cash:.1f}", f"₹{cfo:+.1f}", f"₹{cfi:+.1f}", f"₹{cff:+.1f}", f"₹{cl_cash:.1f}"],
            y=[op_cash, cfo, cfi, cff, 0],
            connector={"line": {"color": "#64748B"}},
            increasing={"marker": {"color": THEME["success"]}},
            decreasing={"marker": {"color": THEME["danger"]}},
            totals={"marker": {"color": THEME["primary"]}}
        ))
        format_plotly_chart(fig_bridge, f"Opening to Closing Cash Waterfall ({selected_fy})")
        st.plotly_chart(fig_bridge, use_container_width=True)

    with col_trend:
        st.markdown("#### 5-Year Cash Flow Activities Trend")
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Bar(x=active_fys, y=[piv_cf.loc[y, "CF_NET_OPERATING"] for y in active_fys], name="CFO (Operating)", marker_color=THEME["success"]))
        fig_trend.add_trace(go.Bar(x=active_fys, y=[piv_cf.loc[y, "CF_NET_INVESTING"] for y in active_fys], name="CFI (Investing)", marker_color=THEME["danger"]))
        fig_trend.add_trace(go.Bar(x=active_fys, y=[piv_cf.loc[y, "CF_NET_FINANCING"] for y in active_fys], name="CFF (Financing)", marker_color=THEME["primary"]))
        fig_trend.update_layout(barmode="group")
        format_plotly_chart(fig_trend, "CFO vs CFI vs CFF Comparison (₹ Crore)")
        st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("---")

    # Multi-Year Statement Table
    st.markdown("#### Full Multi-Year Cash Flow Statement")
    piv_table = loader.get_pivot_statement(statement_type="CASH_FLOW", basis=basis)
    display_df = piv_table[["standard_label"] + active_fys].copy()
    display_df = display_df.rename(columns={"standard_label": "Cash Flow Line Item"})
    for col in active_fys:
        display_df[col] = display_df[col].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")

    st.dataframe(display_df, hide_index=True, use_container_width=True)

    csv_bytes = piv_table[["standard_label"] + active_fys].to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Cash Flow Statement (CSV)",
        data=csv_bytes,
        file_name=f"Apex_{basis}_Cash_Flow.csv",
        mime="text/csv"
    )
