"""
Section 4: Balance Sheet Analysis
Audited balance sheet statement, capital structure composition, and common-size profiling.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.ui_theme import format_plotly_chart, THEME
from src.analytics.common_size import CommonSizeEngine
from src.analytics.growth_cagr import GrowthEngine


def render_balance_sheet(loader, basis, selected_fy):
    st.markdown("### 4. Balance Sheet Analysis")
    st.markdown(
        f"Audited Balance Sheet statement, asset/capital allocation breakdown, "
        f"and common-size vertical structure for **{basis}** reporting."
    )

    piv = loader.get_pivot_statement(statement_type="BALANCE_SHEET", basis=basis)
    fy_columns = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    active_fys = [c for c in fy_columns if c in piv.columns]

    # Verification banner
    bs_row = piv[piv["line_item_code"] == "BS_TOTAL_ASSETS"]
    eq_row = piv[piv["line_item_code"] == "BS_TOTAL_EQUITY_LIABILITIES"]
    if not bs_row.empty and not eq_row.empty:
        val_a = bs_row[selected_fy].values[0]
        val_l = eq_row[selected_fy].values[0]
        diff = round(val_a - val_l, 2)
        if abs(diff) < 0.01:
            st.success(f"✓ Balance Sheet Reconciled for {selected_fy}: Total Assets (₹{val_a:,.2f} Cr) = Total Equity & Liabilities (₹{val_l:,.2f} Cr). Variance: ₹0.00 Cr.")
        else:
            st.error(f"⚠ Balance Sheet Mismatch: Assets ₹{val_a:,.2f} Cr vs Eq+Liab ₹{val_l:,.2f} Cr (Diff: ₹{diff:,.2f} Cr).")

    # Asset & Liability Allocation Visuals
    c_chart1, c_chart2 = st.columns(2)

    with c_chart1:
        st.markdown(f"#### Asset Composition ({selected_fy})")
        # Extract major asset items
        asset_items = {
            "PPE": "BS_PPE",
            "CWIP": "BS_CWIP",
            "Intangible Assets": "BS_INTANGIBLE_ASSETS",
            "Long-Term Investments": "BS_LONG_TERM_INVESTMENTS",
            "Inventories": "BS_INVENTORY",
            "Trade Receivables": "BS_TRADE_RECEIVABLES",
            "Cash & Bank Balances": "BS_CASH_EQUIV",
            "Other Current Assets": "BS_OTHER_CURRENT_ASSETS"
        }
        asset_vals = []
        for name, code in asset_items.items():
            r = piv[piv["line_item_code"] == code]
            val = r[selected_fy].values[0] if not r.empty else 0.0
            asset_vals.append({"Category": name, "Amount": val})

        df_assets = pd.DataFrame(asset_vals)
        fig_assets = px.pie(
            df_assets,
            names="Category",
            values="Amount",
            hole=0.4,
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        format_plotly_chart(fig_assets, f"Asset Allocation Breakdown ({selected_fy})")
        st.plotly_chart(fig_assets, use_container_width=True)

    with c_chart2:
        st.markdown(f"#### Capital & Liability Composition ({selected_fy})")
        liab_items = {
            "Share Capital": "BS_SHARE_CAPITAL",
            "Reserves & Surplus": "BS_RESERVES_SURPLUS",
            "Long-Term Borrowings": "BS_LONG_TERM_BORROWINGS",
            "Lease Liabilities (LT+ST)": "BS_LEASE_LIABILITIES_LT",
            "Trade Payables": "BS_TRADE_PAYABLES",
            "Short-Term Borrowings": "BS_SHORT_TERM_BORROWINGS",
            "Other Current Liab": "BS_OTHER_CURRENT_LIABILITIES"
        }
        liab_vals = []
        for name, code in liab_items.items():
            r = piv[piv["line_item_code"] == code]
            val = r[selected_fy].values[0] if not r.empty else 0.0
            liab_vals.append({"Category": name, "Amount": val})

        df_liab = pd.DataFrame(liab_vals)
        fig_liab = px.pie(
            df_liab,
            names="Category",
            values="Amount",
            hole=0.4,
            color_discrete_sequence=px.colors.sequential.Teal_r
        )
        format_plotly_chart(fig_liab, f"Capital Structure & Liabilities ({selected_fy})")
        st.plotly_chart(fig_liab, use_container_width=True)

    st.markdown("---")

    # Table presentation modes
    view_mode = st.radio(
        "Select Balance Sheet Presentation Mode:",
        ["Standard Figures (₹ Crore)", "Common-Size (% of Total Assets)", "YoY Growth & Variance"],
        horizontal=True
    )

    if view_mode == "Standard Figures (₹ Crore)":
        display_df = piv[["standard_label"] + active_fys].copy()
        display_df = display_df.rename(columns={"standard_label": "Line Item Description"})
        for col in active_fys:
            display_df[col] = display_df[col].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        st.dataframe(display_df, hide_index=True, use_container_width=True)

    elif view_mode == "Common-Size (% of Total Assets)":
        common_df = CommonSizeEngine.compute_balance_sheet_common_size(piv, active_fys)
        display_df = common_df[["standard_label"] + active_fys].copy()
        display_df = display_df.rename(columns={"standard_label": "Line Item Description"})
        for col in active_fys:
            display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}%" if pd.notnull(x) else "-")
        st.dataframe(display_df, hide_index=True, use_container_width=True)

    else:
        growth_df = GrowthEngine.add_growth_metrics_to_table(piv, active_fys)
        cols_to_show = ["standard_label", active_fys[0], active_fys[-1], "Absolute Change", "Total Growth %", f"{len(active_fys)-1}Y CAGR %"]
        display_df = growth_df[cols_to_show].copy()
        display_df = display_df.rename(columns={
            "standard_label": "Line Item Description",
            active_fys[0]: f"Base ({active_fys[0]})",
            active_fys[-1]: f"Latest ({active_fys[-1]})"
        })
        display_df[f"Base ({active_fys[0]})"] = display_df[f"Base ({active_fys[0]})"].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        display_df[f"Latest ({active_fys[-1]})"] = display_df[f"Latest ({active_fys[-1]})"].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        display_df["Absolute Change"] = display_df["Absolute Change"].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")
        display_df["Total Growth %"] = display_df["Total Growth %"].apply(lambda x: f"{x:+.1f}%" if pd.notnull(x) else "-")
        display_df[f"{len(active_fys)-1}Y CAGR %"] = display_df[f"{len(active_fys)-1}Y CAGR %"].apply(lambda x: f"{x:.2f}%" if pd.notnull(x) else "-")
        st.dataframe(display_df, hide_index=True, use_container_width=True)

    csv_bytes = piv[["standard_label"] + active_fys].to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Balance Sheet (CSV)",
        data=csv_bytes,
        file_name=f"Apex_{basis}_Balance_Sheet.csv",
        mime="text/csv"
    )
