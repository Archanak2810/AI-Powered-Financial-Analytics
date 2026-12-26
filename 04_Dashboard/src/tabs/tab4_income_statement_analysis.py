"""
TAB 4: Income Statement Analysis
Structured into two analytical sections:
A. Revenue Analysis & Channel Dynamics
B. Expense Composition & Profitability Waterfall
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.ui_theme import format_plotly_chart, render_kpi_card, get_active_theme
from src.analytics.growth_cagr import GrowthEngine


def render_tab4_income_statement_analysis(loader, basis, selected_fy):
    cfg = get_active_theme()

    st.markdown("### 4. Income Statement Analysis")
    st.caption(
        f"Granular evaluation of operating revenue streams, input cost structure, "
        f"and multi-tier earnings expansion for **Apex Mobility & Engineering Ltd.** under **{basis}** reporting."
    )

    is_df = loader.get_income_statement(basis=basis)
    piv_is = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]

    r_target = piv_is.loc[selected_fy]
    curr_idx = years.index(selected_fy) if selected_fy in years else -1
    prev_fy = years[curr_idx - 1] if curr_idx > 0 else None
    r_prev = piv_is.loc[prev_fy] if prev_fy else None

    sub1, sub2 = st.tabs(["📈 A. Revenue Analysis", "📉 B. Expense & Profitability Analysis"])

    # =========================================================================
    # SUBSECTION A: REVENUE ANALYSIS
    # =========================================================================
    with sub1:
        st.markdown("#### A. Revenue Channels & Top-Line Dynamics")

        rev_ops = r_target["IS_REVENUE_OPS"]
        dom_sales = r_target["IS_DOMESTIC_SALES"]
        exp_sales = r_target["IS_EXPORT_SALES"]
        oth_op = r_target["IS_OTHER_OPERATING_INCOME"]
        oth_inc = r_target["IS_OTHER_INCOME"]
        tot_inc = r_target["IS_TOTAL_INCOME"]

        # Growth & CAGR
        v0 = piv_is.loc[years[0], "IS_REVENUE_OPS"]
        vn = piv_is.loc[years[-1], "IS_REVENUE_OPS"]
        rev_cagr = ((vn / v0) ** (1 / 4) - 1) * 100
        yoy_growth = ((rev_ops - r_prev["IS_REVENUE_OPS"]) / r_prev["IS_REVENUE_OPS"]) * 100 if r_prev is not None else 0.0

        # KPI Cards
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Revenue from Operations", rev_ops, delta=yoy_growth)
        with k2:
            render_kpi_card("Domestic Sales (85%)", dom_sales, subtext=f"{(dom_sales/rev_ops)*100:.1f}% of Revenue")
        with k3:
            render_kpi_card("Export Sales (15%)", exp_sales, subtext=f"{(exp_sales/rev_ops)*100:.1f}% of Revenue")
        with k4:
            render_kpi_card("4-Year Revenue CAGR", f"{rev_cagr:.2f}%", subtext="Annualized Top-Line", is_currency=False)

        # Revenue Charts
        c_r1, c_r2 = st.columns(2)
        with c_r1:
            fig_mix = px.pie(
                pd.DataFrame([
                    {"Channel": "Domestic Sales", "Amount": dom_sales},
                    {"Channel": "Export Sales", "Amount": exp_sales},
                    {"Channel": "Other Operating Income", "Amount": oth_op}
                ]),
                names="Channel", values="Amount", hole=0.45,
                color_discrete_sequence=[cfg["accent_primary"], cfg["accent_gold"], cfg["warning"]]
            )
            format_plotly_chart(fig_mix, f"Revenue Channel Distribution ({selected_fy})")
            st.plotly_chart(fig_mix, use_container_width=True)

        with c_r2:
            fig_stream = go.Figure()
            fig_stream.add_trace(go.Bar(x=years, y=[piv_is.loc[y, "IS_DOMESTIC_SALES"] for y in years], name="Domestic Sales", marker_color=cfg["accent_primary"]))
            fig_stream.add_trace(go.Bar(x=years, y=[piv_is.loc[y, "IS_EXPORT_SALES"] for y in years], name="Export Sales", marker_color=cfg["accent_gold"]))
            fig_stream.add_trace(go.Bar(x=years, y=[piv_is.loc[y, "IS_OTHER_OPERATING_INCOME"] for y in years], name="Other Operating Income", marker_color=cfg["text_secondary"]))
            fig_stream.update_layout(barmode="stack")
            format_plotly_chart(fig_stream, "5-Year Revenue Stream Growth (₹ Crore)")
            st.plotly_chart(fig_stream, use_container_width=True)

        st.markdown("##### Revenue Streams & Other Income Schedule (₹ Crore)")
        disp_rev = pd.DataFrame({
            "Fiscal Year": years,
            "Domestic Sales": [piv_is.loc[y, "IS_DOMESTIC_SALES"] for y in years],
            "Export Sales": [piv_is.loc[y, "IS_EXPORT_SALES"] for y in years],
            "Other Operating Income": [piv_is.loc[y, "IS_OTHER_OPERATING_INCOME"] for y in years],
            "Revenue from Operations": [piv_is.loc[y, "IS_REVENUE_OPS"] for y in years],
            "Other Non-Operating Income": [piv_is.loc[y, "IS_OTHER_INCOME"] for y in years],
            "Total Income": [piv_is.loc[y, "IS_TOTAL_INCOME"] for y in years]
        })
        for c in disp_rev.columns[1:]:
            disp_rev[c] = disp_rev[c].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        st.dataframe(disp_rev, hide_index=True, use_container_width=True)

    # =========================================================================
    # SUBSECTION B: EXPENSE & PROFITABILITY ANALYSIS
    # =========================================================================
    with sub2:
        st.markdown("#### B. Cost Breakdown & Earnings Waterfall")

        cogs = r_target["IS_COGS"]
        gp = r_target["IS_GROSS_PROFIT"]
        ebitda = r_target["IS_EBITDA"]
        ebit = r_target["IS_EBIT"]
        pbt = r_target["IS_PBT"]
        pat = r_target["IS_PAT"]
        tot_op_exp = r_target["IS_TOTAL_OPERATING_EXP"]

        # KPI Row
        p1, p2, p3, p4 = st.columns(4)
        with p1:
            render_kpi_card("Gross Profit", gp, subtext=f"Margin: {(gp/rev_ops)*100:.1f}%")
        with p2:
            render_kpi_card("EBITDA", ebitda, subtext=f"Margin: {(ebitda/rev_ops)*100:.1f}%")
        with p3:
            render_kpi_card("EBIT", ebit, subtext=f"Margin: {(ebit/rev_ops)*100:.1f}%")
        with p4:
            render_kpi_card("Profit After Tax (PAT)", pat, subtext=f"Margin: {(pat/rev_ops)*100:.1f}%")

        # Waterfall Visualization
        emp = r_target["IS_EMPLOYEE_BENEFITS"]
        power = r_target["IS_POWER_FUEL"]
        mfg = r_target["IS_MANUFACTURING_EXP"]
        other_exp = r_target["IS_OTHER_OPERATING_EXP"]
        depr = r_target["IS_DEPRECIATION_AMORT"]
        fin = r_target["IS_FINANCE_COST"]
        tax = r_target["IS_TAX_EXPENSE"]

        fig_waterfall = go.Figure(go.Waterfall(
            name="Profit Waterfall",
            orientation="v",
            measure=["relative", "relative", "total", "relative", "relative", "relative", "relative", "total", "relative", "relative", "total"],
            x=["Revenue from Ops", "COGS", "Gross Profit", "Employee Benefits", "Power & Fuel", "Mfg Exp", "Other Op Exp", "EBITDA", "Depreciation", "Finance & Tax", "PAT"],
            textposition="outside",
            text=[f"₹{rev_ops:.0f}", f"-₹{cogs:.0f}", f"₹{gp:.0f}", f"-₹{emp:.0f}", f"-₹{power:.0f}", f"-₹{mfg:.0f}", f"-₹{other_exp:.0f}", f"₹{ebitda:.0f}", f"-₹{depr:.0f}", f"-₹{fin+tax:.0f}", f"₹{pat:.0f}"],
            y=[rev_ops, -cogs, 0, -emp, -power, -mfg, -other_exp, 0, -depr, -(fin + tax), 0],
            connector={"line": {"color": cfg["text_secondary"]}},
            increasing={"marker": {"color": cfg["success"]}},
            decreasing={"marker": {"color": cfg["danger"]}},
            totals={"marker": {"color": cfg["accent_primary"]}}
        ))
        format_plotly_chart(fig_waterfall, f"Revenue-to-PAT Waterfall Bridge ({selected_fy})", height=410)
        st.plotly_chart(fig_waterfall, use_container_width=True)

        # 5-Year Expense vs Revenue Trends
        col_e1, col_e2 = st.columns(2)
        with col_e1:
            fig_rev_exp = go.Figure()
            fig_rev_exp.add_trace(go.Bar(x=years, y=[piv_is.loc[y, "IS_REVENUE_OPS"] for y in years], name="Revenue from Ops", marker_color=cfg["accent_primary"]))
            fig_rev_exp.add_trace(go.Bar(x=years, y=[piv_is.loc[y, "IS_TOTAL_OPERATING_EXP"] for y in years], name="Operating Expenses", marker_color=cfg["danger"]))
            format_plotly_chart(fig_rev_exp, "Revenue vs Operating Expenses (₹ Crore)")
            st.plotly_chart(fig_rev_exp, use_container_width=True)

        with col_e2:
            fig_prof_trend = go.Figure()
            fig_prof_trend.add_trace(go.Scatter(x=years, y=[(piv_is.loc[y, "IS_GROSS_PROFIT"]/piv_is.loc[y, "IS_REVENUE_OPS"])*100 for y in years], name="Gross Margin %", mode="lines+markers", line={"color": cfg["accent_primary"], "width": 2.5}))
            fig_prof_trend.add_trace(go.Scatter(x=years, y=[(piv_is.loc[y, "IS_EBITDA"]/piv_is.loc[y, "IS_REVENUE_OPS"])*100 for y in years], name="EBITDA Margin %", mode="lines+markers", line={"color": cfg["accent_gold"], "width": 2.5}))
            fig_prof_trend.add_trace(go.Scatter(x=years, y=[(piv_is.loc[y, "IS_PAT"]/piv_is.loc[y, "IS_REVENUE_OPS"])*100 for y in years], name="Net Margin %", mode="lines+markers", line={"color": cfg["success"], "width": 2.5}))
            format_plotly_chart(fig_prof_trend, "5-Year Margin Trajectory (%)")
            st.plotly_chart(fig_prof_trend, use_container_width=True)
