"""
TAB 3: Balance Sheet Analysis
Structured into three analytical sub-sections:
A. Working Capital & Short-Term Items
B. Long-Term Assets & Capital Expenditure
C. Equity & Long-Term Capital Structure
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.ui_theme import format_plotly_chart, render_kpi_card, get_active_theme
from src.analytics.working_capital import WorkingCapitalEngine
from src.analytics.debt_structure import DebtStructureEngine


def render_tab3_balance_sheet_analysis(loader, basis, selected_fy):
    cfg = get_active_theme()

    st.markdown("### 3. Balance Sheet Analysis")
    st.caption(
        f"In-depth forensic dissection of **Apex Mobility & Engineering Ltd.** Balance Sheet under **{basis}** reporting. "
        f"Structured across operational working capital, long-term productive assets, and capital structure solvency."
    )

    bs_df = loader.get_balance_sheet(basis=basis)
    is_df = loader.get_income_statement(basis=basis)
    cf_df = loader.get_cash_flow(basis=basis)

    piv_bs = bs_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    piv_is = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
    piv_cf = cf_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

    years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    curr_idx = years.index(selected_fy) if selected_fy in years else -1
    prev_fy = years[curr_idx - 1] if curr_idx > 0 else None

    r_target_bs = piv_bs.loc[selected_fy]
    r_target_is = piv_is.loc[selected_fy]
    r_target_cf = piv_cf.loc[selected_fy]

    r_prev_bs = piv_bs.loc[prev_fy] if prev_fy else None
    r_prev_is = piv_is.loc[prev_fy] if prev_fy else None

    # Three Sub-tabs
    sub1, sub2, sub3 = st.tabs([
        "⚡ A. Working Capital & Short-Term Items",
        "🏭 B. Long-Term Assets & Capex",
        "🏛 C. Equity & Long-Term Liabilities"
    ])

    # =========================================================================
    # SUBSECTION A: WORKING CAPITAL & SHORT-TERM ITEMS
    # =========================================================================
    with sub1:
        st.markdown("#### A. Working Capital & Operational Liquidity")
        wc_eng = WorkingCapitalEngine(loader)
        wc_records = wc_eng.get_working_capital_breakdown(basis=basis)
        r_wc = wc_records[wc_records["Fiscal Year"] == selected_fy].iloc[0]

        # Working Capital KPIs
        w1, w2, w3, w4 = st.columns(4)
        with w1:
            render_kpi_card("Net Working Capital (NWC)", r_wc["Net Working Capital (NWC)"], subtext="CA minus CL")
        with w2:
            render_kpi_card("Current Ratio", f"{r_wc['Current Ratio']:.2f}x", subtext=f"Quick: {r_wc['Quick Ratio']:.2f}x", is_currency=False)
        with w3:
            render_kpi_card("Cash Conversion Cycle", f"{r_wc['Cash Conversion Cycle (Days)']:.1f} Days", subtext=f"DSO: {r_wc['Receivable Days']:.0f}d, DIO: {r_wc['Inventory Days']:.0f}d", is_currency=False)
        with w4:
            render_kpi_card("Short-Term Borrowings", r_wc["Short Term Borrowings"], subtext="Bank Working Capital Debt")

        # Warning Indicators Section
        st.markdown("##### 🚨 Working Capital Risk & Warning Diagnostics")
        warnings = []
        if r_wc["Receivable Days"] > 85:
            warnings.append(f"• **Elevated Debtor Days**: Customer collection cycle at {r_wc['Receivable Days']:.1f} days indicates credit extension to tier-1 OEM clients.")
        if r_wc["Inventory Days"] > 90:
            warnings.append(f"• **Inventory Build-Up**: Inventory days at {r_wc['Inventory Days']:.1f} days warrants inventory turnover optimization.")
        if r_wc["Current Ratio"] < 1.2:
            warnings.append(f"• **Liquidity Pressure**: Current ratio at {r_wc['Current Ratio']:.2f}x approaches minimum prudential liquidity limits.")
        if r_prev_bs is not None and r_target_bs["BS_SHORT_TERM_BORROWINGS"] > r_prev_bs["BS_SHORT_TERM_BORROWINGS"] * 1.15:
            warnings.append(f"• **Dependence on Short-Term Borrowing**: Short-term debt expanded by {((r_target_bs['BS_SHORT_TERM_BORROWINGS']-r_prev_bs['BS_SHORT_TERM_BORROWINGS'])/r_prev_bs['BS_SHORT_TERM_BORROWINGS'])*100:+.1f}% YoY.")
        
        if warnings:
            for w in warnings:
                st.warning(w)
        else:
            st.success("✓ Working Capital Profile Sound: No critical operational liquidity distortions detected.")

        # Chart: CCC components
        fig_ccc = go.Figure()
        fig_ccc.add_trace(go.Bar(x=wc_records["Fiscal Year"], y=wc_records["Receivable Days"], name="Receivable Days (DSO)", marker_color=cfg["accent_primary"]))
        fig_ccc.add_trace(go.Bar(x=wc_records["Fiscal Year"], y=wc_records["Inventory Days"], name="Inventory Days (DIO)", marker_color=cfg["accent_gold"]))
        fig_ccc.add_trace(go.Bar(x=wc_records["Fiscal Year"], y=-wc_records["Payable Days"], name="Payable Days (DPO)", marker_color=cfg["warning"]))
        fig_ccc.add_trace(go.Scatter(x=wc_records["Fiscal Year"], y=wc_records["Cash Conversion Cycle (Days)"], name="Net CCC (Days)", mode="lines+markers", line={"color": cfg["danger"], "width": 3}))
        format_plotly_chart(fig_ccc, "Working Capital Cycle Days Breakdown")
        st.plotly_chart(fig_ccc, use_container_width=True)

        st.markdown("##### Short-Term Balance Sheet Schedule (₹ Crore)")
        disp_wc = wc_records[["Fiscal Year", "Current Assets", "Current Liabilities", "Net Working Capital (NWC)", "Operating Working Capital (OWC)", "Trade Receivables", "Inventories", "Trade Payables", "Cash & Bank Balances", "Short Term Borrowings"]].copy()
        for col in disp_wc.columns[1:]:
            disp_wc[col] = disp_wc[col].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        st.dataframe(disp_wc, hide_index=True, use_container_width=True)

    # =========================================================================
    # SUBSECTION B: LONG-TERM ASSETS & CAPEX
    # =========================================================================
    with sub2:
        st.markdown("#### B. Long-Term Productive Assets & Capital Expenditure")

        ppe = r_target_bs["BS_PPE"]
        cwip = r_target_bs["BS_CWIP"]
        intangible = r_target_bs["BS_INTANGIBLE_ASSETS"]
        lt_inv = r_target_bs["BS_LONG_TERM_INVESTMENTS"]
        other_nca = r_target_bs["BS_OTHER_NON_CURRENT_ASSETS"]
        tot_nca = r_target_bs["BS_NON_CURRENT_ASSETS"]

        capex = abs(r_target_cf.get("CF_CAPEX", 0.0))
        depr = r_target_is["IS_DEPRECIATION_AMORT"]
        rev = r_target_is["IS_REVENUE_OPS"]

        # Asset Ratios
        cwip_to_ppe = (cwip / ppe) * 100 if ppe > 0 else 0.0
        capex_to_rev = (capex / rev) * 100 if rev > 0 else 0.0
        depr_to_ppe = (depr / ppe) * 100 if ppe > 0 else 0.0
        asset_turnover = rev / tot_nca if tot_nca > 0 else 0.0

        b1, b2, b3, b4 = st.columns(4)
        with b1:
            render_kpi_card("Net PPE (Plant & Property)", ppe, subtext=f"Total NCA: ₹{tot_nca:,.1f} Cr")
        with b2:
            render_kpi_card("Capital WIP (CWIP)", cwip, subtext=f"{cwip_to_ppe:.1f}% of Net PPE")
        with b3:
            render_kpi_card("Capital Expenditure", capex, subtext=f"Capex/Rev: {capex_to_rev:.1f}%")
        with b4:
            render_kpi_card("Asset Turnover Multiple", f"{asset_turnover:.2f}x", subtext=f"Depr/PPE: {depr_to_ppe:.1f}%", is_currency=False)

        # Asset Diagnostics
        st.markdown("##### 🔍 Long-Term Asset Integrity Diagnostics")
        asset_warnings = []
        if cwip_to_ppe > 20.0:
            asset_warnings.append(f"• **High Project Pipeline**: CWIP at {cwip_to_ppe:.1f}% of Net PPE indicates significant capital execution risk. Monitor commissioning dates.")
        if capex_to_rev > 50.0:
            asset_warnings.append(f"• **Aggressive Capital Expenditure**: Capex represents {capex_to_rev:.1f}% of annual revenue, creating organic Free Cash Flow drag.")
        
        if asset_warnings:
            for aw in asset_warnings:
                st.warning(aw)
        else:
            st.info("✓ Long-term asset deployment is within normalized manufacturing expansion thresholds.")

        # Asset Composition Chart
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            df_nca_breakdown = pd.DataFrame([
                {"Category": "Property, Plant & Equipment", "Amount": ppe},
                {"Category": "Capital WIP (CWIP)", "Amount": cwip},
                {"Category": "Intangible Assets", "Amount": intangible},
                {"Category": "Long-Term Investments", "Amount": lt_inv},
                {"Category": "Other Non-Current Assets", "Amount": other_nca}
            ])
            fig_nca = px.pie(df_nca_breakdown, names="Category", values="Amount", hole=0.45, color_discrete_sequence=px.colors.sequential.Blues_r)
            format_plotly_chart(fig_nca, f"Non-Current Asset Composition ({selected_fy})")
            st.plotly_chart(fig_nca, use_container_width=True)

        with col_a2:
            fig_ppe_trend = go.Figure()
            fig_ppe_trend.add_trace(go.Bar(x=years, y=[piv_bs.loc[y, "BS_PPE"] for y in years], name="Net PPE", marker_color=cfg["accent_primary"]))
            fig_ppe_trend.add_trace(go.Bar(x=years, y=[piv_bs.loc[y, "BS_CWIP"] for y in years], name="Capital WIP", marker_color=cfg["accent_gold"]))
            fig_ppe_trend.add_trace(go.Scatter(x=years, y=[abs(piv_cf.loc[y, "CF_CAPEX"]) for y in years], name="Annual Capex", mode="lines+markers", line={"color": cfg["danger"], "width": 2.5}))
            fig_ppe_trend.update_layout(barmode="stack")
            format_plotly_chart(fig_ppe_trend, "Fixed Asset Expansion & Capex (₹ Crore)")
            st.plotly_chart(fig_ppe_trend, use_container_width=True)

    # =========================================================================
    # SUBSECTION C: EQUITY & LONG-TERM LIABILITIES
    # =========================================================================
    with sub3:
        st.markdown("#### C. Equity & Long-Term Capital Structure")
        debt_eng = DebtStructureEngine(loader)
        debt_profile = debt_eng.get_debt_profile(basis=basis)
        r_debt = debt_profile[debt_profile["Fiscal Year"] == selected_fy].iloc[0]

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card("Total Equity (Net Worth)", r_debt["Total Equity"], subtext=f"Share Capital: ₹{r_debt['Share Capital']:,.0f} Cr")
        with c2:
            render_kpi_card("Long-Term Borrowings", r_debt["Long-Term Borrowings"], subtext=f"Total Borrowings: ₹{r_debt['Total Borrowings']:,.0f} Cr")
        with c3:
            render_kpi_card("Gross Debt / Equity", f"{r_debt['Debt-to-Equity']:.2f}x", subtext=f"Net D/E: {r_debt['Net Debt-to-Equity']:.2f}x", is_currency=False)
        with c4:
            render_kpi_card("Interest Coverage Ratio", f"{r_debt['Interest Coverage']:.2f}x", subtext=f"Net Debt/EBITDA: {r_debt['Net Debt-to-EBITDA']:.2f}x", is_currency=False)

        # Capital Stack Chart
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            fig_cap = go.Figure()
            fig_cap.add_trace(go.Bar(x=debt_profile["Fiscal Year"], y=debt_profile["Share Capital"], name="Share Capital", marker_color=cfg["accent_primary"]))
            fig_cap.add_trace(go.Bar(x=debt_profile["Fiscal Year"], y=debt_profile["Reserves & Surplus"], name="Reserves & Surplus", marker_color=cfg["accent_gold"]))
            fig_cap.add_trace(go.Bar(x=debt_profile["Fiscal Year"], y=debt_profile["Long-Term Borrowings"], name="Long-Term Debt", marker_color=cfg["danger"]))
            fig_cap.add_trace(go.Bar(x=debt_profile["Fiscal Year"], y=debt_profile["Total Lease Liabilities"], name="Lease Liabilities", marker_color=cfg["warning"]))
            fig_cap.update_layout(barmode="stack")
            format_plotly_chart(fig_cap, "Capital Structure Stack (₹ Crore)")
            st.plotly_chart(fig_cap, use_container_width=True)

        with col_c2:
            fig_solv = go.Figure()
            fig_solv.add_trace(go.Scatter(x=debt_profile["Fiscal Year"], y=debt_profile["Debt-to-Equity"], name="Debt-to-Equity (x)", mode="lines+markers", line={"color": cfg["danger"], "width": 2.5}))
            fig_solv.add_trace(go.Scatter(x=debt_profile["Fiscal Year"], y=debt_profile["Interest Coverage"], name="Interest Coverage (x)", mode="lines+markers", line={"color": cfg["success"], "width": 2.5}))
            fig_solv.add_trace(go.Scatter(x=debt_profile["Fiscal Year"], y=debt_profile["Net Debt-to-EBITDA"], name="Net Debt / EBITDA (x)", mode="lines+markers", line={"color": cfg["accent_gold"], "width": 2.5}))
            format_plotly_chart(fig_solv, "Solvency & Debt Service Trajectory")
            st.plotly_chart(fig_solv, use_container_width=True)
