"""
Section 2: Revenue and Profitability Analysis
Detailed breakdown of revenue channels, cost structure, margins, and CAGR.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.ui_theme import format_plotly_chart, THEME
from src.analytics.growth_cagr import GrowthEngine


def render_revenue_profitability(loader, basis, selected_fy):
    st.markdown("### 2. Revenue and Profitability Analysis")
    st.markdown(
        f"Granular revenue stream decomposition, expense waterfall, and profitability margin dynamics "
        f"for **Apex Mobility & Engineering Ltd.** under **{basis}** reporting."
    )

    is_df = loader.get_income_statement(basis=basis)
    piv = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]

    # 1. Revenue Channels Breakdown
    col_rev1, col_rev2 = st.columns([1, 1])

    with col_rev1:
        st.markdown("#### Revenue Channel Composition")
        rev_channels = pd.DataFrame({
            "Fiscal Year": years,
            "Domestic Sales": [piv.loc[y, "IS_DOMESTIC_SALES"] for y in years],
            "Export Sales": [piv.loc[y, "IS_EXPORT_SALES"] for y in years],
            "Other Operating Income": [piv.loc[y, "IS_OTHER_OPERATING_INCOME"] for y in years]
        })

        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(
            x=years, y=rev_channels["Domestic Sales"], name="Domestic Sales", marker_color=THEME["primary"]
        ))
        fig_rev.add_trace(go.Bar(
            x=years, y=rev_channels["Export Sales"], name="Export Sales", marker_color=THEME["secondary"]
        ))
        fig_rev.add_trace(go.Bar(
            x=years, y=rev_channels["Other Operating Income"], name="Other Operating Income", marker_color=THEME["accent"]
        ))
        fig_rev.update_layout(barmode="stack")
        format_plotly_chart(fig_rev, "Annual Revenue Stream Breakdown (₹ Crore)")
        st.plotly_chart(fig_rev, use_container_width=True)

    with col_rev2:
        st.markdown(f"#### Revenue Mix ({selected_fy})")
        r_target = piv.loc[selected_fy]
        mix_data = pd.DataFrame({
            "Channel": ["Domestic Sales", "Export Sales", "Other Operating Income"],
            "Amount": [r_target["IS_DOMESTIC_SALES"], r_target["IS_EXPORT_SALES"], r_target["IS_OTHER_OPERATING_INCOME"]]
        })
        fig_pie = px.pie(
            mix_data,
            names="Channel",
            values="Amount",
            hole=0.45,
            color_discrete_sequence=[THEME["primary"], THEME["secondary"], THEME["accent"]]
        )
        format_plotly_chart(fig_pie, f"Revenue Contribution Mix - {selected_fy}")
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown("---")

    # 2. Earnings Waterfall for Selected Year
    st.markdown(f"#### Profit Tier Waterfall Breakdown ({selected_fy})")
    rev = r_target["IS_REVENUE_OPS"]
    cogs = r_target["IS_COGS"]
    emp = r_target["IS_EMPLOYEE_BENEFITS"]
    power = r_target["IS_POWER_FUEL"]
    mfg = r_target["IS_MANUFACTURING_EXP"]
    other_op = r_target["IS_OTHER_OPERATING_EXP"]
    depr = r_target["IS_DEPRECIATION_AMORT"]
    fin = r_target["IS_FINANCE_COST"]
    tax = r_target["IS_TAX_EXPENSE"]
    pat = r_target["IS_PAT"]

    fig_waterfall = go.Figure(go.Waterfall(
        name="P&L Waterfall",
        orientation="v",
        measure=["relative", "relative", "total", "relative", "relative", "relative", "relative", "total", "relative", "relative", "total"],
        x=["Revenue from Ops", "COGS", "Gross Profit", "Employee Benefits", "Power & Fuel", "Mfg Expenses", "Other Op Expenses", "EBITDA", "Depreciation", "Finance Costs & Tax", "PAT"],
        textposition="outside",
        text=[f"₹{rev:.0f}", f"-₹{cogs:.0f}", f"₹{rev-cogs:.0f}", f"-₹{emp:.0f}", f"-₹{power:.0f}", f"-₹{mfg:.0f}", f"-₹{other_op:.0f}", f"₹{r_target['IS_EBITDA']:.0f}", f"-₹{depr:.0f}", f"-₹{fin+tax:.0f}", f"₹{pat:.0f}"],
        y=[rev, -cogs, 0, -emp, -power, -mfg, -other_op, 0, -depr, -(fin + tax), 0],
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        increasing={"marker": {"color": THEME["success"]}},
        decreasing={"marker": {"color": THEME["danger"]}},
        totals={"marker": {"color": THEME["primary"]}}
    ))
    format_plotly_chart(fig_waterfall, f"Revenue-to-PAT Bridge Waterfall (₹ Crore) - {selected_fy}", height=420)
    st.plotly_chart(fig_waterfall, use_container_width=True)

    # 3. Cost Structure Breakdown & Growth Statistics Table
    st.markdown("#### Multi-Year Profitability & Growth Summary")
    growth_data = []
    first_y = years[0]
    last_y = years[-1]
    n_years = len(years) - 1

    for metric_name, line_code in [
        ("Revenue from Operations", "IS_REVENUE_OPS"),
        ("Gross Profit", "IS_GROSS_PROFIT"),
        ("EBITDA", "IS_EBITDA"),
        ("EBIT", "IS_EBIT"),
        ("Profit Before Tax (PBT)", "IS_PBT"),
        ("Profit After Tax (PAT)", "IS_PAT")
    ]:
        v0 = piv.loc[first_y, line_code]
        vn = piv.loc[last_y, line_code]
        cagr = ((vn / v0) ** (1 / n_years) - 1) * 100 if v0 > 0 else 0.0

        row = {"Metric": metric_name}
        for y in years:
            row[y] = f"₹{piv.loc[y, line_code]:,.2f}"
        row["4Y CAGR %"] = f"{cagr:.2f}%"
        growth_data.append(row)

    st.dataframe(pd.DataFrame(growth_data), hide_index=True, use_container_width=True)
