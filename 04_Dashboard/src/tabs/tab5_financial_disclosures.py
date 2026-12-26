"""
TAB 5: Other Critical Financial Disclosures
Structured into five analytical sub-sections:
A. Employee Stock Option Plans (ESOP - Ind AS 102)
B. Lease Obligations (Ind AS 116)
C. Related Party Disclosures (Ind AS 24)
D. Borrowings & Debt Facilities
E. Other Disclosures (Fixed Asset Classes, Contingencies, Derivatives)
Transparently marks unpopulated synthetic subledgers as 'Data Not Available'.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import format_plotly_chart, render_kpi_card, get_active_theme
from src.analytics.disclosures import DisclosuresEngine


def render_dna_badge():
    """Renders a standardized Data Not Available badge."""
    return (
        '<span style="background:#FEF3C7; color:#92400E; padding:3px 10px; '
        'border-radius:4px; font-weight:700; font-size:11px; border:1px solid #FCD34D; '
        'letter-spacing:0.5px; text-transform:uppercase;">Data Not Available</span>'
    )


def render_tab5_financial_disclosures(loader, basis, selected_fy):
    cfg = get_active_theme()

    st.markdown("### 5. Critical Financial Disclosures & Governance Notes")
    st.caption(
        f"Statutory disclosures, off-balance sheet commitments, related-party governance, "
        f"and accounting notes for **Apex Mobility & Engineering Ltd.** under **{basis}** reporting. "
        f"Where granular subledgers are unpopulated in the synthetic database, items are explicitly marked as "
        f"**Data Not Available** in accordance with institutional disclosure standards."
    )

    engine = DisclosuresEngine(loader)

    sub1, sub2, sub3, sub4, sub5 = st.tabs([
        "👥 A. ESOP Schemes",
        "🏢 B. Leases (Ind AS 116)",
        "🤝 C. Related Parties (Ind AS 24)",
        "💳 D. Debt & Borrowings",
        "📋 E. Other Disclosures"
    ])

    # =========================================================================
    # SUBSECTION A: EMPLOYEE STOCK OPTION PLANS (ESOP)
    # =========================================================================
    with sub1:
        st.markdown("#### A. Employee Stock Option Plans (Ind AS 102)")
        st.markdown(
            "Evaluation of long-term executive and employee equity incentive schemes, "
            "equity dilution potential, and vesting schedules."
        )

        esop_data = engine.get_esop_disclosure()

        if esop_data["has_schemes"]:
            schemes_df = esop_data["schemes_df"]
            c1, c2, c3 = st.columns(3)
            with c1:
                render_kpi_card(
                    "Active ESOP Schemes",
                    f"{len(schemes_df)} Schemes",
                    subtext="Board & Shareholder Approved"
                )
            with c2:
                tot_pool = schemes_df["shares_pool_size"].sum() if "shares_pool_size" in schemes_df.columns else 0
                render_kpi_card(
                    "Total Approved Pool Size",
                    f"{tot_pool:,.0f} Shares",
                    subtext="Available for Grant"
                )
            with c3:
                avg_vest = schemes_df["vesting_period_years"].mean() if "vesting_period_years" in schemes_df.columns else 0
                render_kpi_card(
                    "Average Vesting Tenor",
                    f"{avg_vest:.1f} Years",
                    subtext="Graded Vesting Cycle"
                )

            st.markdown("##### Approved ESOP Master Schemes")
            display_schemes = schemes_df.copy()
            if "exercise_price" in display_schemes.columns:
                display_schemes["exercise_price"] = display_schemes["exercise_price"].apply(lambda x: f"₹{x:,.2f}")
            if "shares_pool_size" in display_schemes.columns:
                display_schemes["shares_pool_size"] = display_schemes["shares_pool_size"].apply(lambda x: f"{x:,.0f}")
            display_schemes.columns = [c.replace("_", " ").title() for c in display_schemes.columns]
            st.dataframe(display_schemes, hide_index=True, use_container_width=True)

        st.markdown("---")
        st.markdown(f"##### Annual Grant, Vesting & Exercise Movements {render_dna_badge()}", unsafe_allow_html=True)
        st.info(
            f"ℹ️ **Status**: {esop_data['status_note']}\n\n"
            "While the master scheme parameters (Pool size, Vesting period, Exercise price) are active and registered, "
            "detailed annual exercise ledgers, lapsed grants, and weighted average remaining contractual life schedules "
            "are currently unpopulated in the synthetic schema."
        )

    # =========================================================================
    # SUBSECTION B: LEASES (Ind AS 116)
    # =========================================================================
    with sub2:
        st.markdown("#### B. Lease Obligations (Ind AS 116 Disclosures)")
        st.markdown(
            "Recognition of Right-of-Use (ROU) assets and discounted lease liabilities "
            "segregated into non-current and current maturities on the Balance Sheet."
        )

        lease_data = engine.get_lease_disclosure(basis=basis)
        leases_df = lease_data["reported_leases_df"]

        # Filter target year
        target_lease = leases_df[leases_df["Fiscal Year"] == selected_fy]
        if not target_lease.empty:
            r_lt = target_lease.iloc[0]["Non-Current Lease Liabilities (₹ Cr)"]
            r_st = target_lease.iloc[0]["Current Lease Liabilities (₹ Cr)"]
            r_tot = target_lease.iloc[0]["Total Lease Obligations (₹ Cr)"]

            c1, c2, c3 = st.columns(3)
            with c1:
                render_kpi_card("Total Lease Liabilities", r_tot, subtext=f"As on 31-Mar ({selected_fy})")
            with c2:
                render_kpi_card("Non-Current Portion", r_lt, subtext=f"{(r_lt/r_tot)*100:.1f}% Tenor > 12 Months" if r_tot > 0 else "")
            with c3:
                render_kpi_card("Current Portion", r_st, subtext=f"{(r_st/r_tot)*100:.1f}% Due within 12 Months" if r_tot > 0 else "")

        st.markdown("##### 5-Year Lease Liabilities Trend (₹ Crore)")
        col_fig, col_tbl = st.columns([3, 2])

        with col_fig:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=leases_df["Fiscal Year"],
                y=leases_df["Non-Current Lease Liabilities (₹ Cr)"],
                name="Non-Current Leases",
                marker_color=cfg["primary"]
            ))
            fig.add_trace(go.Bar(
                x=leases_df["Fiscal Year"],
                y=leases_df["Current Lease Liabilities (₹ Cr)"],
                name="Current Leases",
                marker_color=cfg["accent"]
            ))
            fig.update_layout(
                barmode="stack",
                title="Ind AS 116 Reported Lease Maturity Profile",
                yaxis_title="₹ Crore",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(format_plotly_chart(fig), use_container_width=True)

        with col_tbl:
            st.markdown("###### Balance Sheet Reported Schedule")
            fmt_leases = leases_df.copy()
            for col in ["Non-Current Lease Liabilities (₹ Cr)", "Current Lease Liabilities (₹ Cr)", "Total Lease Obligations (₹ Cr)"]:
                fmt_leases[col] = fmt_leases[col].apply(lambda x: f"₹{x:,.2f} Cr")
            st.dataframe(fmt_leases, hide_index=True, use_container_width=True)

        st.markdown("---")
        st.markdown(f"##### Granular ROU Contract Maturity Schedule {render_dna_badge()}", unsafe_allow_html=True)
        st.info(
            f"ℹ️ **Status**: {lease_data['status_note']}\n\n"
            "The contractual maturity ladder (<1 year, 1-3 years, 3-5 years, >5 years) and weighted-average "
            "incremental borrowing rate (IBR) roll-forward schedule are unpopulated in the synthetic child subledger."
        )

    # =========================================================================
    # SUBSECTION C: RELATED PARTY TRANSACTIONS (Ind AS 24)
    # =========================================================================
    with sub3:
        st.markdown("#### C. Related Party Affiliations & Governance (Ind AS 24)")
        st.markdown(
            "Catalog of controlled entities, associate enterprises, key management personnel (KMP), "
            "and promoter group affiliates."
        )

        rp_data = engine.get_related_party_disclosure()

        if rp_data["has_master"]:
            rp_master = rp_data["master_df"]
            c1, c2, c3 = st.columns(3)
            with c1:
                render_kpi_card("Related Entities Registered", f"{len(rp_master)} Entities", subtext="Ind AS 24 Scope")
            with c2:
                subs_cnt = len(rp_master[rp_master["relationship_type"].str.contains("Subsidiary", case=False, na=False)])
                render_kpi_card("Controlled Subsidiaries", f"{subs_cnt} Entities", subtext="Operating Units")
            with c3:
                promoter_cnt = len(rp_master[rp_master["relationship_type"].str.contains("Promoter|Director", case=False, na=False)])
                render_kpi_card("Promoter / Director Entities", f"{promoter_cnt} Entities", subtext="Key Influencers")

            st.markdown("##### Registered Related Party Master Directory")
            display_rp = rp_master.copy()
            display_rp.columns = [c.replace("_", " ").title() for c in display_rp.columns]
            st.dataframe(display_rp, hide_index=True, use_container_width=True)

        st.markdown("---")
        col_tx, col_kmc = st.columns(2)
        with col_tx:
            st.markdown(f"##### Intercompany Transactions Ledger {render_dna_badge()}", unsafe_allow_html=True)
            st.info(
                "Granular arms-length sales, component transfers, brand royalty remittances, and loan advances "
                "between group entities are unpopulated in the synthetic transaction ledger (`related_party_transactions`)."
            )
        with col_kmc:
            st.markdown(f"##### Key Management Personnel (KMP) Remuneration {render_dna_badge()}", unsafe_allow_html=True)
            st.info(
                "Executive director compensation schedules (short-term benefits, post-employment gratuity, "
                "and share-based incentives) are unpopulated in the synthetic schedule (`key_management_compensation`)."
            )

    # =========================================================================
    # SUBSECTION D: DEBT & BORROWINGS
    # =========================================================================
    with sub4:
        st.markdown("#### D. Debt Profile & Borrowings Structure")
        st.markdown(
            "Evaluation of total debt obligations, financing charges, and debt-servicing requirements "
            "across the 5-year historical horizon."
        )

        debt_data = engine.get_debt_disclosure(basis=basis)
        debt_df = debt_data["debt_schedule_df"]

        target_debt = debt_df[debt_df["Fiscal Year"] == selected_fy]
        if not target_debt.empty:
            lt_debt = target_debt.iloc[0]["Long-Term Borrowings (₹ Cr)"]
            st_debt = target_debt.iloc[0]["Short-Term Borrowings (₹ Cr)"]
            tot_debt = target_debt.iloc[0]["Total Borrowings (₹ Cr)"]
            fin_cost = target_debt.iloc[0]["Finance Costs (₹ Cr)"]

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                render_kpi_card("Total Borrowings", tot_debt, subtext="Funded Debt Obligations")
            with c2:
                render_kpi_card("Long-Term Debt", lt_debt, subtext=f"{(lt_debt/tot_debt)*100:.1f}% of Total Debt" if tot_debt > 0 else "")
            with c3:
                render_kpi_card("Short-Term Debt", st_debt, subtext=f"{(st_debt/tot_debt)*100:.1f}% Working Capital Loans" if tot_debt > 0 else "")
            with c4:
                render_kpi_card("Annual Finance Costs", fin_cost, subtext=f"Eff. Rate: {(fin_cost/tot_debt)*100:.2f}%" if tot_debt > 0 else "")

        st.markdown("##### 5-Year Debt Stack & Finance Cost Trend")
        fig_debt = go.Figure()
        fig_debt.add_trace(go.Bar(
            x=debt_df["Fiscal Year"],
            y=debt_df["Long-Term Borrowings (₹ Cr)"],
            name="Long-Term Borrowings",
            marker_color=cfg["primary"]
        ))
        fig_debt.add_trace(go.Bar(
            x=debt_df["Fiscal Year"],
            y=debt_df["Short-Term Borrowings (₹ Cr)"],
            name="Short-Term Borrowings",
            marker_color=cfg["accent"]
        ))
        fig_debt.add_trace(go.Scatter(
            x=debt_df["Fiscal Year"],
            y=debt_df["Finance Costs (₹ Cr)"],
            name="Finance Costs",
            yaxis="y2",
            line=dict(color=cfg["gold"], width=3),
            mode="lines+markers"
        ))
        fig_debt.update_layout(
            barmode="stack",
            title="Debt Composition vs Annual Finance Cost Burden",
            yaxis_title="Total Debt (₹ Cr)",
            yaxis2=dict(
                title="Finance Costs (₹ Cr)",
                overlaying="y",
                side="right",
                showgrid=False
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(format_plotly_chart(fig_debt), use_container_width=True)

        st.markdown("###### Historical Borrowings Summary")
        fmt_debt = debt_df.copy()
        for col in ["Long-Term Borrowings (₹ Cr)", "Short-Term Borrowings (₹ Cr)", "Total Borrowings (₹ Cr)", "Finance Costs (₹ Cr)", "Net Borrowing Inflow / (Outflow) (₹ Cr)"]:
            fmt_debt[col] = fmt_debt[col].apply(lambda x: f"₹{x:,.2f} Cr")
        st.dataframe(fmt_debt, hide_index=True, use_container_width=True)

        st.markdown("---")
        st.markdown(f"##### Credit Ratings & Banking Covenants Schedule {render_dna_badge()}", unsafe_allow_html=True)
        st.info(
            f"ℹ️ **Status**: {debt_data['status_note']}\n\n"
            "While debt totals, balance sheet line items, and cash flow debt servicing are fully modeled, "
            "granular facility sanctions, bank hypothecation liens, and rating letters (CRISIL/ICRA) "
            "are unpopulated in the synthetic schema (`ratings_and_covenants`)."
        )

    # =========================================================================
    # SUBSECTION E: OTHER DISCLOSURES
    # =========================================================================
    with sub5:
        st.markdown("#### E. Other Disclosures & Accounting Schedules")

        other_data = engine.get_other_disclosures()

        # Fixed Assets Master
        st.markdown("##### 1. Fixed Asset Classes & Depreciation Methods (Ind AS 16)")
        st.markdown(
            "Institutional breakdown of property, plant, equipment, and intangible assets, "
            "including estimated useful lives and depreciation accounting policies."
        )

        asset_classes = other_data["asset_classes_df"]
        if len(asset_classes) > 0:
            disp_assets = asset_classes.copy()
            disp_assets.columns = [c.replace("_", " ").title() for c in disp_assets.columns]
            st.dataframe(disp_assets, hide_index=True, use_container_width=True)

        st.markdown("---")
        col_o1, col_o2 = st.columns(2)

        with col_o1:
            st.markdown(f"##### 2. Contingent Liabilities (Ind AS 37) {render_dna_badge()}", unsafe_allow_html=True)
            st.info(
                "Tax dispute litigations, bank guarantees outstanding to customers, "
                "and corporate guarantees issued on behalf of subsidiaries are currently "
                "unpopulated in the synthetic subledger (`contingent_liabilities`). "
                "No off-balance sheet loss provisions are required."
            )

        with col_o2:
            st.markdown(f"##### 3. Derivative Financial Instruments (Ind AS 109) {render_dna_badge()}", unsafe_allow_html=True)
            st.info(
                "Foreign currency forward exchange contracts (USD/EUR hedges for export receivables) "
                "and interest rate swap (IRS) agreements are unpopulated in the synthetic subledger "
                "(`derivative_instruments`). All assets/liabilities are valued at spot accounting cost."
            )
