"""
Section 6: Working Capital Analysis
Operating liquidity, working capital components, and Cash Conversion Cycle (CCC).
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import format_plotly_chart, render_kpi_card, THEME
from src.analytics.working_capital import WorkingCapitalEngine


def render_working_capital(loader, basis, selected_fy):
    st.markdown("### 6. Working Capital Analysis")
    st.markdown(
        f"Operational liquidity profiling, working capital components, "
        f"and Cash Conversion Cycle (CCC) dynamics for **{basis}** reporting."
    )

    wc_eng = WorkingCapitalEngine(loader)
    wc_df = wc_eng.get_working_capital_breakdown(basis=basis)

    r_target = wc_df[wc_df["Fiscal Year"] == selected_fy].iloc[0]

    # KPI Cards
    w1, w2, w3, w4 = st.columns(4)
    with w1:
        render_kpi_card("Net Working Capital (NWC)", r_target["Net Working Capital (NWC)"], subtext="Current Assets minus Current Liab")
    with w2:
        render_kpi_card("Operating WC (OWC)", r_target["Operating Working Capital (OWC)"], subtext="Receivables + Inventory - Payables")
    with w3:
        render_kpi_card("Cash Conversion Cycle", f"{r_target['Cash Conversion Cycle (Days)']:.1f} Days", subtext="Inv + Rec - Pay Days", is_currency=False)
    with w4:
        render_kpi_card("Current Ratio", f"{r_target['Current Ratio']:.2f}x", subtext=f"Quick: {r_target['Quick Ratio']:.2f}x", is_currency=False)

    st.markdown("---")

    # Visualizations: 1. Working Capital Cycle Days & 2. NWC vs OWC Trend
    c_cycle, c_comp = st.columns(2)

    with c_cycle:
        st.markdown("#### Working Capital Cycle Days Trajectory")
        fig_cycle = go.Figure()
        fig_cycle.add_trace(go.Bar(x=wc_df["Fiscal Year"], y=wc_df["Inventory Days"], name="Inventory Days", marker_color=THEME["secondary"]))
        fig_cycle.add_trace(go.Bar(x=wc_df["Fiscal Year"], y=wc_df["Receivable Days"], name="Receivable Days", marker_color=THEME["primary"]))
        fig_cycle.add_trace(go.Bar(x=wc_df["Fiscal Year"], y=-wc_df["Payable Days"], name="Payable Days (Financing)", marker_color=THEME["warning"]))
        fig_cycle.add_trace(go.Scatter(
            x=wc_df["Fiscal Year"],
            y=wc_df["Cash Conversion Cycle (Days)"],
            name="Net CCC (Days)",
            mode="lines+markers",
            line={"color": THEME["danger"], "width": 3},
            marker={"size": 8}
        ))
        format_plotly_chart(fig_cycle, "Cash Conversion Cycle Breakdown (Days)")
        st.plotly_chart(fig_cycle, use_container_width=True)

    with c_comp:
        st.markdown("#### NWC & Working Capital Components (₹ Crore)")
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Scatter(x=wc_df["Fiscal Year"], y=wc_df["Net Working Capital (NWC)"], name="Net Working Capital", mode="lines+markers", line={"color": THEME["primary"], "width": 2.5}))
        fig_comp.add_trace(go.Scatter(x=wc_df["Fiscal Year"], y=wc_df["Operating Working Capital (OWC)"], name="Operating Working Capital", mode="lines+markers", line={"color": THEME["accent"], "width": 2.5}))
        fig_comp.add_trace(go.Bar(x=wc_df["Fiscal Year"], y=wc_df["Inventories"], name="Inventories", marker_color="#94A3B8"))
        fig_comp.add_trace(go.Bar(x=wc_df["Fiscal Year"], y=wc_df["Trade Receivables"], name="Trade Receivables", marker_color="#64748B"))
        format_plotly_chart(fig_comp, "Working Capital Components vs NWC (₹ Crore)")
        st.plotly_chart(fig_comp, use_container_width=True)

    st.markdown("---")

    # Multi-Year Working Capital Schedule Table
    st.markdown("#### Multi-Year Working Capital Schedule")
    display_df = wc_df.copy()
    format_cols_cr = ["Current Assets", "Current Liabilities", "Net Working Capital (NWC)", "Operating Working Capital (OWC)", "Inventories", "Trade Receivables", "Trade Payables", "Cash & Bank Balances", "Short Term Borrowings"]
    for c in format_cols_cr:
        display_df[c] = display_df[c].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")

    st.dataframe(display_df, hide_index=True, use_container_width=True)
