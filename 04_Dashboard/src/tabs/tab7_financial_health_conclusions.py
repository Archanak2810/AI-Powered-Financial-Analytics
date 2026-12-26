"""
TAB 7: Financial Health Scorecard & Strategic Conclusions
All scores, ratings, data coverage, audit status, and conclusions are computed
dynamically from actual database/CSV records. No hardcoded scores or static grades.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.ui_theme import get_active_theme, render_kpi_card
from src.analytics.financial_health import FinancialHealthEngine


def render_tab7_financial_health_conclusions(loader, basis, selected_fy):
    cfg = get_active_theme()

    st.markdown("### 7. Financial Health Scorecard & Analytical Conclusions")
    st.caption(
        f"Dynamic 8-pillar evaluation of **Apex Mobility & Engineering Ltd.** under **{basis}** reporting for **{selected_fy}**. "
        f"Thresholds shown are **illustrative internal analytical thresholds** (external industry benchmarks are not available in this dataset)."
    )

    engine = FinancialHealthEngine(loader)
    conclusions = engine.get_strategic_conclusions(basis=basis, fiscal_year=selected_fy)
    scorecard_df = conclusions["scorecard_df"]
    meta = conclusions["meta"]

    if scorecard_df.empty:
        st.warning("Insufficient Data to compute Financial Health Scorecard.")
        return

    comp_score = meta["composite_score"]
    comp_rating = meta["composite_rating"]
    coverage = meta["data_coverage_pct"]
    cagr_val = meta["cagr_or_growth"]
    cfo_pat = meta["cfo_to_pat"]

    # =========================================================================
    # 1. DYNAMIC TOP METRIC CARDS
    # =========================================================================
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Weighted Composite Score",
            f"{comp_score:.1f} / 100" if pd.notna(comp_score) else "Insufficient Data",
            subtext=f"Rating: {comp_rating} (Illustrative)",
            is_currency=False
        )
    with k2:
        growth_str = f"{cagr_val:+.2f}%" if pd.notna(cagr_val) else "N/A (Initial FY)"
        render_kpi_card(
            "Top-Line Expansion",
            growth_str,
            subtext=f"Up to {selected_fy}",
            is_currency=False
        )
    with k3:
        cfo_str = f"{cfo_pat:.2f}x PAT" if pd.notna(cfo_pat) else "N/A"
        render_kpi_card(
            "Cash Conversion (CFO/PAT)",
            cfo_str,
            subtext=f"Data Coverage: {coverage:.0f}%",
            is_currency=False
        )
    with k4:
        audit_disp = meta["audit_opinion"] if meta["audit_available"] else "Not Available"
        audit_sub = meta["auditor_name"] if meta["audit_available"] else "Audit Information: Not Available"
        render_kpi_card(
            "Audit Record Status",
            audit_disp,
            subtext=audit_sub,
            is_currency=False
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 2. RADAR CHART & DYNAMIC SUMMARY
    # =========================================================================
    c_radar, c_info = st.columns([3, 2])
    valid_df = scorecard_df[scorecard_df["Score"].notna()]

    with c_radar:
        if not valid_df.empty:
            pillars = valid_df["Pillar"].tolist()
            scores = valid_df["Score"].tolist()
            radar_cats = pillars + [pillars[0]]
            radar_scores = scores + [scores[0]]
            target_line = [75.0] * len(radar_cats)

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=target_line, theta=radar_cats, name="Illustrative Target (75.0)",
                line=dict(color=cfg["text_secondary"], width=1.5, dash="dash"), fill="none"
            ))
            fig_radar.add_trace(go.Scatterpolar(
                r=radar_scores, theta=radar_cats, name=f"Apex ({selected_fy} {basis})",
                line=dict(color=cfg["accent_primary"], width=2.5), fill="toself",
                fillcolor="rgba(50, 133, 213, 0.22)"
            ))
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100], showgrid=True, gridcolor=cfg["grid_color"],
                                    tickfont=dict(size=10, color=cfg["text_secondary"])),
                    angularaxis=dict(tickfont=dict(size=11, color=cfg["text_primary"]), linecolor=cfg["card_border"]),
                    bgcolor=cfg["card_bg"]
                ),
                title={"text": f"Dynamic Pillar Radar ({selected_fy} — {basis})", "font": {"size": 13, "color": cfg["text_primary"]}},
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
                margin=dict(l=40, r=40, t=50, b=40),
                paper_bgcolor=cfg["card_bg"],
                height=390
            )
            st.plotly_chart(fig_radar, use_container_width=True)

    with c_info:
        top_row = valid_df.loc[valid_df["Score"].idxmax()] if not valid_df.empty else None
        low_row = valid_df.loc[valid_df["Score"].idxmin()] if not valid_df.empty else None
        top_txt = f"{top_row['Pillar']} ({top_row['Score']:.1f} pts)" if top_row is not None else "N/A"
        low_txt = f"{low_row['Pillar']} ({low_row['Score']:.1f} pts)" if low_row is not None else "N/A"

        summary_html = f"""
        <div style="background:{cfg['card_bg']}; border:1px solid {cfg['card_border']}; padding:20px; border-radius:8px; height:390px; display:flex; flex-direction:column; justify-content:space-between;">
          <div>
            <h4 style="color:{cfg['text_primary']}; margin-top:0; font-size:1.05rem;">Dynamic Diagnostic Summary</h4>
            <p style="color:{cfg['text_secondary']}; font-size:0.88rem; line-height:1.5;">
              Computed weighted score for <strong>{selected_fy} ({basis})</strong> is <strong>{comp_score:.1f}/100 ({comp_rating})</strong>,
              with <strong>{coverage:.0f}%</strong> pillar data coverage.
            </p>
            <ul style="color:{cfg['text_secondary']}; font-size:0.85rem; line-height:1.55; padding-left:18px;">
              <li><strong>Highest Scoring Pillar:</strong> {top_txt}</li>
              <li><strong>Lowest Scoring Pillar:</strong> {low_txt}</li>
              <li><strong>Scoring Basis:</strong> Transparent linear scaling against illustrative internal thresholds.</li>
            </ul>
          </div>
          <div style="font-size:0.78rem; color:{cfg['text_secondary']}; border-top:1px solid {cfg['card_border']}; padding-top:8px;">
            Note: Scores update dynamically across Fiscal Years and Reporting Bases.
          </div>
        </div>
        """
        st.html(summary_html)

    st.markdown("<br>", unsafe_allow_html=True)

    # =========================================================================
    # 3. DETAILED SCORECARD TABLE
    # =========================================================================
    st.markdown("#### Detailed Pillar Scoring & Methodology Table")
    disp_df = scorecard_df.copy()
    disp_df["Weight"] = disp_df["Weight"].apply(lambda w: f"{w*100:.0f}%")
    disp_df["Score"] = disp_df["Score"].apply(lambda s: f"{s:.1f}" if pd.notna(s) else "Insufficient Data")
    st.dataframe(disp_df, hide_index=True, use_container_width=True)

    st.markdown("---")

    # =========================================================================
    # 4. KEY STRENGTHS, WATCH ITEMS & INVESTIGATION AREAS
    # =========================================================================
    st.markdown("#### Data-Driven Strengths & Areas Requiring Investigation")
    c_str, c_inv = st.columns(2)
    with c_str:
        st.markdown("##### Key Strengths Observed")
        for item in conclusions["strengths"]:
            st.markdown(f"- {item}")
    with c_inv:
        st.markdown("##### Watch Items & Investigation Areas")
        for item in conclusions["watch_items"] + conclusions["investigations"]:
            st.markdown(f"- {item}")

    st.markdown("---")

    # =========================================================================
    # 5. AUDIT INFORMATION (FROM SOURCE TABLE OR EXPLICIT NOT AVAILABLE)
    # =========================================================================
    st.markdown("#### Audit Information (Source Record)")
    if meta["audit_available"]:
        st.info(
            f"**Auditor (Synthetic Record)**: {meta['auditor_name']} | "
            f"**Opinion**: `{meta['audit_opinion']}` ({selected_fy} {basis})\n\n"
            f"**Key Audit Matters (Synthetic Scenario)**: {meta['audit_kams']}"
        )
    else:
        st.warning("Audit Information: Not Available for the selected period and reporting basis.")
