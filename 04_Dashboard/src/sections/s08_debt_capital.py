"""
Section 8: Debt and Capital Structure
Borrowings breakdown, Net Debt trajectory, Interest Coverage, and Capital Employed.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import format_plotly_chart, render_kpi_card, THEME
from src.analytics.debt_structure import DebtStructureEngine


def render_debt_capital(loader, basis, selected_fy):
    st.markdown("### 8. Debt and Capital Structure Analysis")
    st.markdown(
        f"Borrowings composition, lease obligations, net debt trajectory, "
        f"and leverage sustainability metrics for **{basis}** reporting."
    )

    debt_eng = DebtStructureEngine(loader)
    debt_df = debt_eng.get_debt_profile(basis=basis)

    r_target = debt_df[debt_df["Fiscal Year"] == selected_fy].iloc[0]

    # KPI Cards
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        render_kpi_card("Gross Debt", r_target["Gross Debt"], subtext=f"Borrowings + Leases")
    with b2:
        render_kpi_card("Cash & Liquid Assets", r_target["Cash & Liquid Assets"], subtext="Cash + Bank Balances")
    with b3:
        render_kpi_card("Net Debt", r_target["Net Debt"], subtext=f"Net D/E: {r_target['Net Debt-to-Equity']:.2f}x")
    with b4:
        render_kpi_card("Interest Coverage", f"{r_target['Interest Coverage']:.2f}x", subtext=f"Net Debt/EBITDA: {r_target['Net Debt-to-EBITDA']:.2f}x", is_currency=False)

    st.markdown("---")

    # Visualizations: 1. Debt Stack Breakdown & 2. Leverage & Coverage Ratios
    c_debt1, c_debt2 = st.columns(2)

    with c_debt1:
        st.markdown("#### Debt Composition Trajectory (₹ Crore)")
        fig_stack = go.Figure()
        fig_stack.add_trace(go.Bar(x=debt_df["Fiscal Year"], y=debt_df["Long-Term Borrowings"], name="Long-Term Borrowings", marker_color=THEME["primary"]))
        fig_stack.add_trace(go.Bar(x=debt_df["Fiscal Year"], y=debt_df["Short-Term Borrowings"], name="Short-Term Borrowings", marker_color=THEME["secondary"]))
        fig_stack.add_trace(go.Bar(x=debt_df["Fiscal Year"], y=debt_df["Total Lease Liabilities"], name="Lease Liabilities", marker_color=THEME["warning"]))
        fig_stack.add_trace(go.Scatter(x=debt_df["Fiscal Year"], y=debt_df["Net Debt"], name="Net Debt", mode="lines+markers", line={"color": THEME["danger"], "width": 3}))
        fig_stack.update_layout(barmode="stack")
        format_plotly_chart(fig_stack, "Total Debt Stack & Net Debt Trend")
        st.plotly_chart(fig_stack, use_container_width=True)

    with c_debt2:
        st.markdown("#### Solvency & Coverage Trajectory")
        fig_cov = go.Figure()
        fig_cov.add_trace(go.Scatter(x=debt_df["Fiscal Year"], y=debt_df["Debt-to-Equity"], name="Debt-to-Equity (x)", mode="lines+markers", line={"color": THEME["danger"], "width": 2.5}))
        fig_cov.add_trace(go.Scatter(x=debt_df["Fiscal Year"], y=debt_df["Net Debt-to-EBITDA"], name="Net Debt / EBITDA (x)", mode="lines+markers", line={"color": THEME["warning"], "width": 2.5}))
        fig_cov.add_trace(go.Scatter(x=debt_df["Fiscal Year"], y=debt_df["Interest Coverage"], name="Interest Coverage (x)", mode="lines+markers", line={"color": THEME["success"], "width": 2.5}))
        format_plotly_chart(fig_cov, "Solvency & Coverage Multiples")
        st.plotly_chart(fig_cov, use_container_width=True)

    st.markdown("---")

    # Multi-Year Debt Schedule Table
    st.markdown("#### Multi-Year Debt & Capital Schedule")
    display_df = debt_df.copy()
    cr_cols = ["Long-Term Borrowings", "Short-Term Borrowings", "Total Borrowings", "Long-Term Lease Liabilities", "Short-Term Lease Liabilities", "Total Lease Liabilities", "Gross Debt", "Cash & Liquid Assets", "Net Debt", "Total Equity", "Capital Employed"]
    for c in cr_cols:
        display_df[c] = display_df[c].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")

    display_df["Debt-to-Equity"] = display_df["Debt-to-Equity"].apply(lambda x: f"{x:.2f}x")
    display_df["Net Debt-to-Equity"] = display_df["Net Debt-to-Equity"].apply(lambda x: f"{x:.2f}x")
    display_df["Net Debt-to-EBITDA"] = display_df["Net Debt-to-EBITDA"].apply(lambda x: f"{x:.2f}x")
    display_df["Interest Coverage"] = display_df["Interest Coverage"].apply(lambda x: f"{x:.2f}x")

    st.dataframe(display_df, hide_index=True, use_container_width=True)
