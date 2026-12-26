"""
Section 3: Income Statement Analysis
Complete multi-year P&L statement, common-size analysis, and YoY line-item variance.
"""

import streamlit as st
import pandas as pd
from src.analytics.common_size import CommonSizeEngine
from src.analytics.growth_cagr import GrowthEngine


def render_income_statement(loader, basis, selected_fy):
    st.markdown("### 3. Income Statement Analysis")
    st.markdown(
        f"Multi-year audited statement of profit and loss, common-size vertical analysis, "
        f"and variance metrics for **{basis}** reporting."
    )

    # 1. Fetch Pivoted Income Statement
    piv = loader.get_pivot_statement(statement_type="INCOME_STATEMENT", basis=basis)
    fy_columns = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    active_fys = [c for c in fy_columns if c in piv.columns]

    view_mode = st.radio(
        "Select Statement Presentation Mode:",
        ["Standard Figures (₹ Crore)", "Common-Size (% of Revenue)", "YoY Growth & Variance"],
        horizontal=True
    )

    if view_mode == "Standard Figures (₹ Crore)":
        display_df = piv[["standard_label"] + active_fys].copy()
        display_df = display_df.rename(columns={"standard_label": "Line Item Description"})

        # Format currency
        for col in active_fys:
            display_df[col] = display_df[col].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")

        st.dataframe(display_df, hide_index=True, use_container_width=True)

    elif view_mode == "Common-Size (% of Revenue)":
        common_df = CommonSizeEngine.compute_income_statement_common_size(piv, active_fys)
        display_df = common_df[["standard_label"] + active_fys].copy()
        display_df = display_df.rename(columns={"standard_label": "Line Item Description"})

        # Format percentage
        for col in active_fys:
            display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}%" if pd.notnull(x) else "-")

        st.dataframe(display_df, hide_index=True, use_container_width=True)

    else:
        # Growth & Variance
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

    # Download Button
    csv_bytes = piv[["standard_label"] + active_fys].to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Income Statement (CSV)",
        data=csv_bytes,
        file_name=f"Apex_{basis}_Income_Statement.csv",
        mime="text/csv"
    )
