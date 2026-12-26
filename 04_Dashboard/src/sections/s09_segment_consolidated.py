"""
Section 9: Segment and Consolidated Analysis
Standalone vs Consolidated variance, subsidiary contribution, and business segment breakdown.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.ui_theme import format_plotly_chart, render_kpi_card, THEME
from src.analytics.segment_analysis import SegmentConsolidationEngine


def render_segment_consolidated(loader, basis, selected_fy):
    st.markdown("### 9. Segment and Consolidated Analysis")
    st.markdown(
        "Comparative evaluation of **Standalone (Parent legal entity)** versus "
        "**Consolidated (Group including Indian & German subsidiaries)** performance, "
        "and divisional contribution across operating business segments."
    )

    engine = SegmentConsolidationEngine(loader)
    comp_df = engine.get_standalone_vs_consolidated()
    r_target = comp_df[comp_df["Fiscal Year"] == selected_fy].iloc[0]

    # Executive Uplift KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Consolidated Revenue Uplift", r_target["Revenue Uplift"], subtext=f"+{r_target['Revenue Uplift %']:.1f}% vs Standalone")
    with k2:
        render_kpi_card("Consolidated PAT Uplift", r_target["PAT Uplift"], subtext=f"+{r_target['PAT Uplift %']:.1f}% vs Standalone")
    with k3:
        render_kpi_card("Assets Expansion", r_target["Assets Expansion"], subtext="Group Asset Base")
    with k4:
        render_kpi_card("Subsidiary PAT Share", f"{r_target['Subsidiary PAT Contribution %']:.1f}%", subtext="Share of Total Group PAT", is_currency=False)

    st.markdown("---")

    # 1. Comparative Visualizations: Standalone vs Consolidated Revenue & PAT
    c_s1, c_s2 = st.columns(2)

    with c_s1:
        st.markdown("#### Revenue: Standalone vs Consolidated (₹ Crore)")
        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["Revenue (Standalone)"], name="Standalone Revenue", marker_color=THEME["primary"]))
        fig_rev.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["Revenue Uplift"], name="Subsidiary Revenue Uplift", marker_color=THEME["secondary"]))
        fig_rev.update_layout(barmode="stack")
        format_plotly_chart(fig_rev, "Consolidated Revenue Stack (₹ Crore)")
        st.plotly_chart(fig_rev, use_container_width=True)

    with c_s2:
        st.markdown("#### PAT: Standalone vs Consolidated (₹ Crore)")
        fig_pat = go.Figure()
        fig_pat.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["PAT (Standalone)"], name="Standalone PAT", marker_color=THEME["accent"]))
        fig_pat.add_trace(go.Bar(x=comp_df["Fiscal Year"], y=comp_df["PAT Uplift"], name="Subsidiary PAT Uplift", marker_color=THEME["success"]))
        fig_pat.update_layout(barmode="stack")
        format_plotly_chart(fig_pat, "Consolidated PAT Stack (₹ Crore)")
        st.plotly_chart(fig_pat, use_container_width=True)

    st.markdown("---")

    # 2. Subsidiary Profile & Business Segments
    col_sub, col_seg = st.columns([1, 1])

    with col_sub:
        st.markdown("#### Consolidated Group Entities")
        entities_df = loader.get_group_entities()
        if not entities_df.empty:
            sub_display = entities_df[["entity_name", "entity_type", "entity_country", "ownership_percentage", "consolidation_method"]].drop_duplicates()
            sub_display = sub_display.rename(columns={
                "entity_name": "Entity Name",
                "entity_type": "Type",
                "entity_country": "Country",
                "ownership_percentage": "Ownership %",
                "consolidation_method": "Method"
            })
            st.dataframe(sub_display, hide_index=True, use_container_width=True)
        else:
            st.info("No group entity metadata records found.")

    with col_seg:
        st.markdown(f"#### Business Segment Breakdown ({selected_fy})")
        seg_df = engine.get_segment_breakdown(fiscal_year=selected_fy, basis=basis)
        fig_seg = px.pie(
            seg_df,
            names="Segment Name",
            values="Segment Revenue (₹ Cr)",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Prism
        )
        format_plotly_chart(fig_seg, f"Segment Revenue Contribution ({selected_fy})")
        st.plotly_chart(fig_seg, use_container_width=True)

    st.markdown("##### Segment Performance Matrix")
    st.dataframe(seg_df, hide_index=True, use_container_width=True)

    st.markdown("---")

    # Multi-Year Standalone vs Consolidated Table
    st.markdown("#### Multi-Year Standalone vs Consolidated Reconciliation")
    disp_comp = comp_df.copy()
    cr_cols = [
        "Revenue (Standalone)", "Revenue (Consolidated)", "Revenue Uplift",
        "EBITDA (Standalone)", "EBITDA (Consolidated)", "EBITDA Uplift",
        "PAT (Standalone)", "PAT (Consolidated)", "PAT Uplift",
        "Total Assets (Standalone)", "Total Assets (Consolidated)", "Assets Expansion",
        "Equity (Standalone)", "Equity (Consolidated)", "Equity Uplift",
        "CFO (Standalone)", "CFO (Consolidated)"
    ]
    for c in cr_cols:
        disp_comp[c] = disp_comp[c].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "-")

    disp_comp["Revenue Uplift %"] = disp_comp["Revenue Uplift %"].apply(lambda x: f"{x:+.1f}%")
    disp_comp["PAT Uplift %"] = disp_comp["PAT Uplift %"].apply(lambda x: f"{x:+.1f}%")
    disp_comp["Subsidiary PAT Contribution %"] = disp_comp["Subsidiary PAT Contribution %"].apply(lambda x: f"{x:.1f}%")

    st.dataframe(disp_comp, hide_index=True, use_container_width=True)
