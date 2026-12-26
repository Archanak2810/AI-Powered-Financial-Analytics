"""
TAB 2: Common-Size & Cash Flow Analysis
Combines vertical common-size statement profiling with cash flow activities,
free cash flow (FCF), waterfall bridge, and CFO vs PAT earnings quality checks.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import format_plotly_chart, render_kpi_card, get_active_theme
from src.analytics.common_size import CommonSizeEngine


def render_tab2_common_size_cash_flow(loader, basis, selected_fy):
    cfg = get_active_theme()
    
    subtab_cs, subtab_cf = st.tabs(["📊 A. Common-Size Analysis", "💧 B. Cash Flow Analysis"])

    # =========================================================================
    # SUBSECTION A: COMMON-SIZE ANALYSIS
    # =========================================================================
    with subtab_cs:
        st.markdown("#### A. Common-Size Financial Statement Analysis")
        st.caption(
            f"Normalized vertical financial analysis for **Apex Mobility & Engineering Ltd.** "
            f"under **{basis}** reporting. All Income Statement lines normalized to Revenue from Operations (100%) "
            f"and Balance Sheet lines to Total Assets (100%)."
        )

        fy_columns = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]

        cs_choice = st.radio("Select Common-Size Statement:", ["Income Statement (% of Revenue)", "Balance Sheet (% of Total Assets)"], horizontal=True)

        if cs_choice == "Income Statement (% of Revenue)":
            piv_is = loader.get_pivot_statement("INCOME_STATEMENT", basis=basis)
            cs_is = CommonSizeEngine.compute_income_statement_common_size(piv_is, fy_columns)

            st.markdown("##### 5-Year Common-Size Income Statement")
            disp_is = cs_is[["standard_label"] + fy_columns].copy()
            disp_is = disp_is.rename(columns={"standard_label": "Line Item Description"})
            for c in fy_columns:
                disp_is[c] = disp_is[c].apply(lambda x: f"{x:.2f}%" if pd.notnull(x) else "-")
            st.dataframe(disp_is, hide_index=True, use_container_width=True)

            # Dual Representation Mode: Common-Size % vs Absolute ₹ in Crores
            c_mode, c_hint = st.columns([2, 3])
            with c_mode:
                is_chart_mode = st.radio(
                    "P&L Chart Representation:",
                    ["Common-Size Margins (% of Revenue)", "Absolute Growth (₹ in Crores)"],
                    horizontal=True,
                    key="is_cs_chart_mode"
                )
            with c_hint:
                if is_chart_mode == "Common-Size Margins (% of Revenue)":
                    st.info("💡 **Dataset Note:** In this synthetic dataset, P&L expense ratios are fixed percentages of Revenue (COGS = 64.0%, EBITDA = 16.5%, PAT = 8.48%) while absolute revenue and costs expand at a uniform +12.0% annual CAGR.")

            if is_chart_mode == "Common-Size Margins (% of Revenue)":
                margin_lines = ["IS_COGS", "IS_EMPLOYEE_BENEFITS", "IS_EBITDA", "IS_EBIT", "IS_PAT"]
                cs_margins = cs_is[cs_is["line_item_code"].isin(margin_lines)]
                fig_cs_is = go.Figure()
                for _, r in cs_margins.iterrows():
                    fig_cs_is.add_trace(go.Scatter(
                        x=fy_columns, y=[r[y] for y in fy_columns], name=r["standard_label"],
                        mode="lines+markers", line={"width": 2.5},
                        hovertemplate="%{x}<br><b>%{fullData.name}</b>: %{y:.2f}% of Revenue<extra></extra>"
                    ))
                format_plotly_chart(fig_cs_is, "Key P&L Cost & Profit Margins Trajectory (% of Revenue)")
                fig_cs_is.update_layout(yaxis=dict(title="% of Revenue", ticksuffix="%"))
                st.plotly_chart(fig_cs_is, use_container_width=True)
            else:
                abs_lines = ["IS_REVENUE_OPS", "IS_COGS", "IS_EBITDA", "IS_EBIT", "IS_EMPLOYEE_BENEFITS", "IS_PAT"]
                abs_data = piv_is[piv_is["line_item_code"].isin(abs_lines)].copy()
                fig_abs_is = go.Figure()
                for _, r in abs_data.iterrows():
                    fig_abs_is.add_trace(go.Scatter(
                        x=fy_columns, y=[r[y] for y in fy_columns], name=r["standard_label"],
                        mode="lines+markers", line={"width": 2.5},
                        hovertemplate="%{x}<br><b>%{fullData.name}</b>: ₹%{y:,.2f} Cr<extra></extra>"
                    ))
                format_plotly_chart(fig_abs_is, "Key P&L Financial Expansion Trajectory (₹ in Crores)")
                fig_abs_is.update_layout(yaxis=dict(title="₹ in Crores", tickprefix="₹", ticksuffix=" Cr"))
                st.plotly_chart(fig_abs_is, use_container_width=True)

        else:
            piv_bs = loader.get_pivot_statement("BALANCE_SHEET", basis=basis)
            cs_bs = CommonSizeEngine.compute_balance_sheet_common_size(piv_bs, fy_columns)

            st.markdown("##### 5-Year Common-Size Balance Sheet")
            disp_bs = cs_bs[["standard_label"] + fy_columns].copy()
            disp_bs = disp_bs.rename(columns={"standard_label": "Line Item Description"})
            for c in fy_columns:
                disp_bs[c] = disp_bs[c].apply(lambda x: f"{x:.2f}%" if pd.notnull(x) else "-")
            st.dataframe(disp_bs, hide_index=True, use_container_width=True)

            # Dual Representation Mode for Balance Sheet
            c_bs_mode, c_bs_hint = st.columns([2, 3])
            with c_bs_mode:
                bs_chart_mode = st.radio(
                    "Balance Sheet Chart Representation:",
                    ["Common-Size Structure (% of Total Assets)", "Absolute Balances (₹ in Crores)"],
                    horizontal=True,
                    key="bs_cs_chart_mode"
                )
            with c_bs_hint:
                if bs_chart_mode == "Common-Size Structure (% of Total Assets)":
                    st.info("💡 **Dataset Note:** Non-Current Assets (52%) and Current Assets (48%) are modeled at constant proportions, while Capital Structure shows debt-to-equity leverage changes across the 5 years.")

            if bs_chart_mode == "Common-Size Structure (% of Total Assets)":
                structure_lines = ["BS_NON_CURRENT_ASSETS", "BS_CURRENT_ASSETS", "BS_EQUITY", "BS_NON_CURRENT_LIABILITIES", "BS_CURRENT_LIABILITIES"]
                cs_struct = cs_bs[cs_bs["line_item_code"].isin(structure_lines)]
                fig_cs_bs = go.Figure()
                for _, r in cs_struct.iterrows():
                    fig_cs_bs.add_trace(go.Scatter(
                        x=fy_columns, y=[r[y] for y in fy_columns], name=r["standard_label"],
                        mode="lines+markers", line={"width": 2.5},
                        hovertemplate="%{x}<br><b>%{fullData.name}</b>: %{y:.2f}% of Total Assets<extra></extra>"
                    ))
                format_plotly_chart(fig_cs_bs, "Asset & Capital Structure Trajectory (% of Total Assets)")
                fig_cs_bs.update_layout(yaxis=dict(title="% of Total Assets", ticksuffix="%"))
                st.plotly_chart(fig_cs_bs, use_container_width=True)
            else:
                bs_abs_lines = ["BS_TOTAL_ASSETS", "BS_NON_CURRENT_ASSETS", "BS_CURRENT_ASSETS", "BS_EQUITY", "BS_NON_CURRENT_LIABILITIES", "BS_CURRENT_LIABILITIES"]
                bs_abs_data = piv_bs[piv_bs["line_item_code"].isin(bs_abs_lines)].copy()
                fig_abs_bs = go.Figure()
                for _, r in bs_abs_data.iterrows():
                    fig_abs_bs.add_trace(go.Scatter(
                        x=fy_columns, y=[r[y] for y in fy_columns], name=r["standard_label"],
                        mode="lines+markers", line={"width": 2.5},
                        hovertemplate="%{x}<br><b>%{fullData.name}</b>: ₹%{y:,.2f} Cr<extra></extra>"
                    ))
                format_plotly_chart(fig_abs_bs, "Balance Sheet Absolute Financial Balances (₹ in Crores)")
                fig_abs_bs.update_layout(yaxis=dict(title="₹ in Crores", tickprefix="₹", ticksuffix=" Cr"))
                st.plotly_chart(fig_abs_bs, use_container_width=True)

    # =========================================================================
    # SUBSECTION B: CASH FLOW ANALYSIS
    # =========================================================================
    with subtab_cf:
        st.markdown("#### B. Comprehensive Cash Flow Analysis")
        st.caption(
            f"Evaluation of operating, investing, and financing cash flows, "
            f"Free Cash Flow (FCF), cash conversion velocity, and forensic earnings support for **{selected_fy}**."
        )

        cf_df = loader.get_cash_flow(basis=basis)
        is_df = loader.get_income_statement(basis=basis)
        bs_df = loader.get_balance_sheet(basis=basis)

        piv_cf = cf_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_is = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_bs = bs_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

        years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
        r_cf = piv_cf.loc[selected_fy]
        r_is = piv_is.loc[selected_fy]
        r_bs = piv_bs.loc[selected_fy]

        cfo = r_cf["CF_NET_OPERATING"]
        cfi = r_cf["CF_NET_INVESTING"]
        cff = r_cf["CF_NET_FINANCING"]
        net_change = r_cf["CF_NET_CHANGE_CASH"]
        op_cash = r_cf["CF_OPENING_CASH"]
        cl_cash = r_cf["CF_CLOSING_CASH"]
        bs_cash = r_bs["BS_CASH_EQUIV"]
        capex = abs(r_cf.get("CF_CAPEX", 0.0))
        fcf = cfo - capex
        pat = r_is["IS_PAT"]
        conv_ratio = (cfo / pat) * 100 if pat > 0 else 0.0

        # KPI Cards Row
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Operating Cash Flow (CFO)", cfo, subtext=f"Conversion: {conv_ratio:.1f}% of PAT")
        with k2:
            render_kpi_card("Investing Cash Flow (CFI)", cfi, subtext=f"Capex: ₹{capex:,.2f} Cr")
        with k3:
            render_kpi_card("Financing Cash Flow (CFF)", cff, subtext="Debt & Dividend Flows")
        with k4:
            render_kpi_card("Free Cash Flow (FCF)", fcf, subtext="CFO minus Capex")

        # Forensic Callout: CFO vs PAT Earnings Support Check
        if cfo >= pat:
            st.success(
                f"✓ High Earnings Quality: Operating cash flow (₹{cfo:,.2f} Cr) exceeds reported Profit After Tax (₹{pat:,.2f} Cr) "
                f"by ₹{cfo-pat:,.2f} Cr ({conv_ratio:.1f}% cash conversion). Reported profits are fully backed by liquid cash generation."
            )
        else:
            st.warning(
                f"⚠ Cash Flow Divergence: CFO (₹{cfo:,.2f} Cr) is below reported PAT (₹{pat:,.2f} Cr). "
                f"Cash conversion is at {conv_ratio:.1f}%, indicating working capital absorption."
            )

        st.markdown("---")

        # Cash Flow Visualizations
        col_w1, col_w2 = st.columns(2)

        with col_w1:
            st.markdown(f"##### Cash Flow Bridge Waterfall ({selected_fy})")
            fig_bridge = go.Figure(go.Waterfall(
                name="Cash Bridge",
                orientation="v",
                measure=["absolute", "relative", "relative", "relative", "total"],
                x=["Opening Cash", "Operating (CFO)", "Investing (CFI)", "Financing (CFF)", "Closing Cash"],
                textposition="outside",
                text=[f"₹{op_cash:.1f}", f"₹{cfo:+.1f}", f"₹{cfi:+.1f}", f"₹{cff:+.1f}", f"₹{cl_cash:.1f}"],
                y=[op_cash, cfo, cfi, cff, 0],
                connector={"line": {"color": cfg["text_secondary"]}},
                increasing={"marker": {"color": cfg["success"]}},
                decreasing={"marker": {"color": cfg["danger"]}},
                totals={"marker": {"color": cfg["accent_primary"]}}
            ))
            format_plotly_chart(fig_bridge, f"Opening to Closing Cash Waterfall ({selected_fy})")
            st.plotly_chart(fig_bridge, use_container_width=True)

        with col_w2:
            st.markdown("##### 5-Year Cash Activity Trends & Generation")
            fig_trend = go.Figure()
            fig_trend.add_trace(go.Bar(x=years, y=[piv_cf.loc[y, "CF_NET_OPERATING"] for y in years], name="CFO (Operating)", marker_color=cfg["success"]))
            fig_trend.add_trace(go.Bar(x=years, y=[piv_cf.loc[y, "CF_NET_INVESTING"] for y in years], name="CFI (Investing)", marker_color=cfg["danger"]))
            fig_trend.add_trace(go.Bar(x=years, y=[piv_cf.loc[y, "CF_NET_FINANCING"] for y in years], name="CFF (Financing)", marker_color=cfg["accent_primary"]))
            fig_trend.add_trace(go.Scatter(x=years, y=[piv_cf.loc[y, "CF_NET_CHANGE_CASH"] for y in years], name="Net Change in Cash", mode="lines+markers", line={"color": cfg["accent_gold"], "width": 3}))
            fig_trend.update_layout(barmode="group")
            format_plotly_chart(fig_trend, "CFO vs CFI vs CFF Comparison (₹ Crore)")
            st.plotly_chart(fig_trend, use_container_width=True)

        # Multi-Year Cash Flow Statement Table
        st.markdown("##### Multi-Year Statement of Cash Flows")
        piv_table = loader.get_pivot_statement("CASH_FLOW", basis=basis)
        display_df = piv_table[["standard_label"] + years].copy()
        display_df = display_df.rename(columns={"standard_label": "Cash Flow Line Item"})
        for col in years:
            display_df[col] = display_df[col].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        st.dataframe(display_df, hide_index=True, use_container_width=True)
