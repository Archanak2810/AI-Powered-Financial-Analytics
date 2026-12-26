"""
Apex Mobility & Engineering Ltd. - Financial Intelligence Terminal
Single-Page Master Application with 7 Interactive Horizontal Tabs
Visual Theme: Light Institutional (Default) & Optional Premium Dark Terminal
"""

import io
import streamlit as st
import pandas as pd
from src.data_loader import DataLoader
from src.data_validator import DataValidator
from src.ui_theme import apply_theme, render_terminal_header

# Import All 7 Analytical Tab Modules
from src.tabs.tab1_executive_overview import render_tab1_executive_overview
from src.tabs.tab2_common_size_cash_flow import render_tab2_common_size_cash_flow
from src.tabs.tab3_balance_sheet_analysis import render_tab3_balance_sheet_analysis
from src.tabs.tab4_income_statement_analysis import render_tab4_income_statement_analysis
from src.tabs.tab5_financial_disclosures import render_tab5_financial_disclosures
from src.tabs.tab6_red_flag_detection import render_tab6_red_flag_detection
from src.tabs.tab7_financial_health_conclusions import render_tab7_financial_health_conclusions

st.set_page_config(
    page_title="Apex Mobility | Financial Intelligence Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_resource
def get_data_loader():
    """Caches the single DataLoader instance across Streamlit reruns."""
    return DataLoader()


def render_sidebar_audit_modal(loader):
    """Renders automated reconciliation audit expander in sidebar."""
    with st.sidebar.expander("🛡️ Database Reconciliation Audit", expanded=False):
        validator = DataValidator(loader)
        report = validator.run_full_validation()

        if report["all_passed"]:
            st.success("✅ 100% RECONCILIATION PASSED\nAll 10 statements satisfy BS = L+E and CF tie-outs.")
        else:
            st.error("⚠️ Audit discrepancies flagged.")

        summary_df = pd.DataFrame([report["summary"]])
        st.dataframe(summary_df, hide_index=True, use_container_width=True)


def build_download_model_csv(loader, basis):
    """Generates an in-memory CSV containing all 3 financial statements for download."""
    is_df = loader.get_income_statement(basis=basis)
    bs_df = loader.get_balance_sheet(basis=basis)
    cf_df = loader.get_cash_flow(basis=basis)

    combined = pd.concat([is_df, bs_df, cf_df], ignore_index=True)
    csv_buffer = io.StringIO()
    combined.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue().encode("utf-8")


def main():
    loader = get_data_loader()

    # =========================================================================
    # SIDEBAR: CONTROLS & THEME SWITCHER
    # =========================================================================
    st.sidebar.markdown("## 🏢 Apex Mobility & Eng.")
    st.sidebar.markdown("**Financial Intelligence Terminal**")
    st.sidebar.caption(f"Connection: `{loader.get_source_mode()}`")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🎨 Visual Theme")
    theme_options = ["Light Institutional", "Premium Dark Terminal"]
    qp_theme = st.query_params.get("theme", None)
    default_theme_idx = 1 if qp_theme == "dark" else (0 if st.session_state.get("active_theme", "Light Institutional") == "Light Institutional" else 1)
    selected_theme = st.sidebar.radio(
        "Display Mode:",
        theme_options,
        index=default_theme_idx,
        help="Switch between Light Institutional (Default) and Premium Dark Terminal."
    )
    st.session_state["active_theme"] = selected_theme
    apply_theme(selected_theme)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚙ Analysis Parameters")

    basis = st.sidebar.radio(
        "Reporting Basis:",
        ["STANDALONE", "CONSOLIDATED"],
        index=0,
        help="Standalone reflects parent entity; Consolidated includes subsidiaries."
    )

    selected_fy = st.sidebar.selectbox(
        "Target Financial Year:",
        ["FY2025-26", "FY2024-25", "FY2023-24", "FY2022-23", "FY2021-22"],
        index=0,
        help="Primary reporting year for granular metrics, KPI deltas, and schedules."
    )

    currency = st.sidebar.selectbox(
        "Reporting Currency:",
        ["INR (₹)"],
        index=0,
        help="Source financial statements are denominated in Indian Rupees (INR)."
    )

    unit_map = {
        "Crores (₹ Cr)": (1.0, "₹ Cr"),
        "Lakhs (₹ L)": (100.0, "₹ L"),
        "Millions (₹ M)": (10.0, "₹ M"),
    }
    selected_unit = st.sidebar.selectbox(
        "Presentation Unit:",
        list(unit_map.keys()),
        index=0,
        help="Scales KPI card figures consistently from base INR Crores."
    )
    st.session_state["unit_mult"], st.session_state["unit_short"] = unit_map[selected_unit]

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💾 Data Export")
    csv_bytes = build_download_model_csv(loader, basis)
    st.sidebar.download_button(
        label=f"📥 Export {basis} Model (CSV)",
        data=csv_bytes,
        file_name=f"Apex_Mobility_{basis}_Financial_Model.csv",
        mime="text/csv",
        help="Download complete historical dataset containing Balance Sheet, P&L, and Cash Flow statements."
    )

    render_sidebar_audit_modal(loader)

    st.sidebar.markdown("---")
    st.sidebar.caption("Synthetic demonstration dataset calibrated to Ind AS.")
    st.sidebar.caption(f"Base source unit: INR Crores | Display: {selected_unit}")

    # =========================================================================
    # TOP TERMINAL BANNER
    # =========================================================================
    render_terminal_header(
        company_name="Apex Mobility & Engineering Ltd.",
        title="Financial Intelligence Terminal",
        basis=basis,
        fiscal_year=selected_fy,
        currency=currency,
        unit=selected_unit
    )

    # Support optional ?tab= query parameter for direct view navigation/capture
    qp_tab = st.query_params.get("tab", None)
    if qp_tab == "1":
        render_tab1_executive_overview(loader, basis, selected_fy)
        return
    elif qp_tab == "2":
        render_tab2_common_size_cash_flow(loader, basis, selected_fy)
        return
    elif qp_tab == "3":
        render_tab3_balance_sheet_analysis(loader, basis, selected_fy)
        return
    elif qp_tab == "4":
        render_tab4_income_statement_analysis(loader, basis, selected_fy)
        return
    elif qp_tab == "5":
        render_tab5_financial_disclosures(loader, basis, selected_fy)
        return
    elif qp_tab == "6":
        render_tab6_red_flag_detection(loader, basis, selected_fy)
        return
    elif qp_tab == "7":
        render_tab7_financial_health_conclusions(loader, basis, selected_fy)
        return
    elif qp_tab == "dq":
        st.markdown("### Data Quality & Integrity Validation Results")
        validator = DataValidator(loader)
        rep = validator.run_full_validation()
        st.success(f"Source: {rep['summary']['Active Data Source']} | BS: {rep['summary']['Balance Sheet Pass Rate']} | IS: {rep['summary']['Income Statement Pass Rate']} | CF: {rep['summary']['Cash Flow Pass Rate']}")
        st.markdown("#### Balance Sheet Reconciliation")
        st.dataframe(rep["balance_sheet"], hide_index=True, use_container_width=True)
        st.markdown("#### Income Statement Validation")
        st.dataframe(rep["income_statement"], hide_index=True, use_container_width=True)
        st.markdown("#### Cash Flow & BS Cash Tie-Out")
        st.dataframe(rep["cash_flow"], hide_index=True, use_container_width=True)
        return
    elif qp_tab == "parity":
        from pathlib import Path
        st.markdown("### SQL vs Python KPI Parity Reconciliation")
        p_csv = Path(__file__).parent.parent / "06_Reports_And_Exports" / "sql_python_reconciliation.csv"
        if not p_csv.exists():
            p_csv = Path(__file__).parent / "06_Reports_And_Exports" / "sql_python_reconciliation.csv"
        if not p_csv.exists():
            p_csv = Path("Financial-Intelligence-Terminal/06_Reports_And_Exports/sql_python_reconciliation.csv")
        if p_csv.exists():
            df_p = pd.read_csv(p_csv)
            c1, c2, c3 = st.columns(3)
            c1.metric("Total KPI Comparisons", len(df_p))
            c2.metric("PASS", int((df_p["reconciliation_status"] == "PASS").sum()))
            c3.metric("FAIL", int((df_p["reconciliation_status"] == "FAIL").sum()))
            st.dataframe(df_p[df_p["fiscal_year"] == selected_fy], hide_index=True, use_container_width=True)
        else:
            st.warning("sql_python_reconciliation.csv not found.")
        return

    # =========================================================================
    # 7 INTERACTIVE HORIZONTAL TABS
    # =========================================================================
    t1, t2, t3, t4, t5, t6, t7 = st.tabs([
        "1. Executive Overview",
        "2. Common-Size & Cash Flow",
        "3. Balance Sheet Analysis",
        "4. Income Statement",
        "5. Financial Disclosures",
        "6. Red Flag Detection",
        "7. Financial Health & Conclusions",
    ])

    with t1:
        render_tab1_executive_overview(loader, basis, selected_fy)
    with t2:
        render_tab2_common_size_cash_flow(loader, basis, selected_fy)
    with t3:
        render_tab3_balance_sheet_analysis(loader, basis, selected_fy)
    with t4:
        render_tab4_income_statement_analysis(loader, basis, selected_fy)
    with t5:
        render_tab5_financial_disclosures(loader, basis, selected_fy)
    with t6:
        render_tab6_red_flag_detection(loader, basis, selected_fy)
    with t7:
        render_tab7_financial_health_conclusions(loader, basis, selected_fy)


if __name__ == "__main__":
    main()
