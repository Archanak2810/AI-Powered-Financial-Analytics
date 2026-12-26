"""
Apex Mobility & Engineering Ltd. - Dynamic Financial Health & Conclusions Engine
Computes all pillar scores, composite health score, data coverage, audit status,
and analytical conclusions dynamically from actual database/CSV records.
All thresholds are explicitly labeled as illustrative analytical thresholds.
"""

import numpy as np
import pandas as pd
from src.analytics.ratios import RatioEngine
from src.data_validator import DataValidator


def _clamp(val, lo=0.0, hi=100.0):
    return float(max(lo, min(hi, val)))


def _score_higher_better(val, low_zero, target_high):
    """Linearly maps val in [low_zero, target_high] -> [0, 100]."""
    if pd.isna(val):
        return np.nan
    if target_high == low_zero:
        return 50.0
    return round(_clamp(((val - low_zero) / (target_high - low_zero)) * 100.0), 1)


def _score_lower_better(val, target_low, high_zero):
    """Linearly maps val in [target_low, high_zero] -> [100, 0]."""
    if pd.isna(val):
        return np.nan
    if high_zero == target_low:
        return 50.0
    return round(_clamp(((high_zero - val) / (high_zero - target_low)) * 100.0), 1)


def _rating_from_score(score):
    if pd.isna(score):
        return "Insufficient Data"
    if score >= 80.0:
        return "Strong"
    if score >= 60.0:
        return "Stable"
    if score >= 40.0:
        return "Moderate"
    return "Watch"


class FinancialHealthEngine:
    def __init__(self, data_loader):
        self.loader = data_loader
        self.ratio_engine = RatioEngine(data_loader)

    def generate_health_scorecard(self, basis="STANDALONE", fiscal_year="FY2025-26"):
        """
        Dynamically evaluates 8 financial pillars for the selected fiscal year & reporting basis:
          1. Top-Line Growth (10%)
          2. Operating Profitability (15%)
          3. Short-Term Liquidity (15%)
          4. Solvency & Debt Service (15%)
          5. Working Capital Efficiency (10%)
          6. Cash Flow Generation (15%)
          7. Capital Allocation & FCF (10%)
          8. Data Quality & Audit Availability (10%)
        """
        ratios_df = self.ratio_engine.get_all_ratios(basis=basis)
        if ratios_df.empty:
            return pd.DataFrame(), {"composite_score": np.nan, "data_coverage_pct": 0.0, "audit_available": False}

        sel_rows = ratios_df[ratios_df["Fiscal Year"] == fiscal_year]
        if sel_rows.empty:
            sel_rows = ratios_df.iloc[[-1]]
            fiscal_year = sel_rows.iloc[0]["Fiscal Year"]

        r = sel_rows.iloc[0]
        first_r = ratios_df.iloc[0]
        n_years = len(ratios_df)

        # 1. Top-Line Growth (YoY or multi-year CAGR up to selected_fy)
        rev_curr = r["REVENUE"]
        rev_yoy = r["REVENUE_GROWTH"]
        idx_pos = ratios_df.index[ratios_df["Fiscal Year"] == fiscal_year][0]
        if idx_pos > 0 and pd.notna(first_r["REVENUE"]) and first_r["REVENUE"] > 0:
            cagr = ((rev_curr / first_r["REVENUE"]) ** (1.0 / idx_pos) - 1.0) * 100.0
            growth_metric_val = cagr
            growth_label = f"{idx_pos}-Yr Revenue CAGR: {cagr:.2f}% | YoY: {rev_yoy:.2f}%"
        elif pd.notna(rev_yoy):
            growth_metric_val = rev_yoy
            growth_label = f"YoY Revenue Growth: {rev_yoy:.2f}%"
        else:
            growth_metric_val = np.nan
            growth_label = f"Revenue: ₹{rev_curr:,.1f} Cr (Initial Year — No Prior YoY)"

        s_growth = _score_higher_better(growth_metric_val, -5.0, 15.0)
        pillars = [{
            "Pillar": "Top-Line Growth",
            "Weight": 0.10,
            "Score": s_growth,
            "Core Metric": growth_label,
            "Threshold (Illustrative)": "0% to 15% annual expansion",
            "Formula": "Linear scale: -5% -> 0 pts, +15% -> 100 pts",
            "Rating": _rating_from_score(s_growth),
            "Data Availability": "Available" if pd.notna(s_growth) else "Insufficient Data (Initial FY)",
            "Analytical Commentary": (
                f"Revenue stands at ₹{rev_curr:,.1f} Cr ({growth_label})."
                if pd.notna(s_growth) else
                f"Initial reporting period (₹{rev_curr:,.1f} Cr); prior-year revenue unavailable for growth scoring."
            ),
        }]

        # 2. Operating Profitability
        ebitda_m = r["EBITDA_MARGIN"]
        net_m = r["NET_PROFIT_MARGIN"]
        roe = r["RETURN_ON_EQUITY"]
        s_ebitda = _score_higher_better(ebitda_m, 4.0, 20.0)
        s_npm = _score_higher_better(net_m, 0.0, 12.0)
        s_roe = _score_higher_better(roe, 0.0, 18.0)
        s_prof = round(float(np.nanmean([s_ebitda, s_npm, s_roe])), 1)
        pillars.append({
            "Pillar": "Operating Profitability",
            "Weight": 0.15,
            "Score": s_prof,
            "Core Metric": f"EBITDA: {ebitda_m:.2f}% | PAT: {net_m:.2f}% | ROE: {roe:.2f}%",
            "Threshold (Illustrative)": "EBITDA >= 15%, NPM >= 8%, ROE >= 15%",
            "Formula": "Mean of scaled EBITDA Margin, Net Margin, and ROE",
            "Rating": _rating_from_score(s_prof),
            "Data Availability": "Available" if pd.notna(s_prof) else "Not Available",
            "Analytical Commentary": f"EBITDA margin of {ebitda_m:.2f}% and PAT margin of {net_m:.2f}% yield {roe:.2f}% ROE on average equity.",
        })

        # 3. Short-Term Liquidity
        cr = r["CURRENT_RATIO"]
        qr = r["QUICK_RATIO"]
        s_cr = _score_higher_better(cr, 0.8, 1.8)
        s_qr = _score_higher_better(qr, 0.5, 1.3)
        s_liq = round(float(np.nanmean([s_cr, s_qr])), 1)
        pillars.append({
            "Pillar": "Short-Term Liquidity",
            "Weight": 0.15,
            "Score": s_liq,
            "Core Metric": f"Current Ratio: {cr:.2f}x | Quick Ratio: {qr:.2f}x",
            "Threshold (Illustrative)": "CR >= 1.33x, QR >= 0.90x",
            "Formula": "Mean of scaled Current Ratio [0.8-1.8x] and Quick Ratio [0.5-1.3x]",
            "Rating": _rating_from_score(s_liq),
            "Data Availability": "Available" if pd.notna(s_liq) else "Not Available",
            "Analytical Commentary": f"Current assets cover current liabilities {cr:.2f}x ({qr:.2f}x excluding inventory).",
        })

        # 4. Solvency & Debt Service
        de = r["DEBT_TO_EQUITY"]
        ic = r["INTEREST_COVERAGE"]
        s_de = _score_lower_better(de, 0.3, 2.0)
        s_ic = _score_higher_better(ic, 1.5, 5.0)
        s_solv = round(float(np.nanmean([s_de, s_ic])), 1)
        pillars.append({
            "Pillar": "Solvency & Debt Service",
            "Weight": 0.15,
            "Score": s_solv,
            "Core Metric": f"Gross D/E: {de:.2f}x | ICR: {ic:.2f}x",
            "Threshold (Illustrative)": "D/E <= 1.00x, ICR >= 3.00x",
            "Formula": "Mean of inverse D/E [0.3-2.0x] and Interest Coverage [1.5-5.0x]",
            "Rating": _rating_from_score(s_solv),
            "Data Availability": "Available" if pd.notna(s_solv) else "Not Available",
            "Analytical Commentary": f"Gross Debt (incl. leases) to Equity is {de:.2f}x with EBIT covering finance costs {ic:.2f}x.",
        })

        # 5. Working Capital Efficiency
        ccc = r["CASH_CONVERSION_CYCLE"]
        dso = r["RECEIVABLE_DAYS"]
        dio = r["INVENTORY_DAYS"]
        s_ccc = _score_lower_better(ccc, 30.0, 150.0)
        pillars.append({
            "Pillar": "Working Capital Efficiency",
            "Weight": 0.10,
            "Score": s_ccc,
            "Core Metric": f"CCC: {ccc:.1f}d (DSO: {dso:.1f}d, DIO: {dio:.1f}d)",
            "Threshold (Illustrative)": "Cash Conversion Cycle <= 60 days",
            "Formula": "Inverse linear scale: CCC 30d -> 100 pts, 150d -> 0 pts",
            "Rating": _rating_from_score(s_ccc),
            "Data Availability": "Available" if pd.notna(s_ccc) else "Not Available",
            "Analytical Commentary": f"Cash conversion cycle stands at {ccc:.1f} days (Receivable days: {dso:.1f}d, Inventory days: {dio:.1f}d).",
        })

        # 6. Cash Flow Generation
        cfo = r["OPERATING_CASH_FLOW"]
        pat = r["PAT"]
        cfo_pat = r["CFO_TO_PAT"]
        s_cf = _score_higher_better(cfo_pat, 0.4, 1.2)
        pillars.append({
            "Pillar": "Cash Flow Generation",
            "Weight": 0.15,
            "Score": s_cf,
            "Core Metric": f"CFO: ₹{cfo:,.1f} Cr | CFO/PAT: {cfo_pat:.2f}x",
            "Threshold (Illustrative)": "CFO / PAT >= 1.00x",
            "Formula": "Linear scale: CFO/PAT 0.40x -> 0 pts, 1.20x -> 100 pts",
            "Rating": _rating_from_score(s_cf),
            "Data Availability": "Available" if pd.notna(s_cf) else "Not Available",
            "Analytical Commentary": f"Operating cash flow of ₹{cfo:,.1f} Cr represents {cfo_pat*100:.1f}% of reported PAT (₹{pat:,.1f} Cr).",
        })

        # 7. Capital Allocation & FCF
        fcf = r["FREE_CASH_FLOW"]
        fcf_margin = r["FCF_MARGIN"]
        capex_rev = r["CAPEX_TO_REVENUE"]
        s_fcf = _score_higher_better(fcf_margin, -20.0, 10.0)
        pillars.append({
            "Pillar": "Capital Allocation & FCF",
            "Weight": 0.10,
            "Score": s_fcf,
            "Core Metric": f"FCF: ₹{fcf:,.1f} Cr ({fcf_margin:.1f}% rev) | Capex: {capex_rev:.1f}% rev",
            "Threshold (Illustrative)": "Positive Free Cash Flow Margin (> 0%)",
            "Formula": "Linear scale: FCF Margin -20% -> 0 pts, +10% -> 100 pts",
            "Rating": _rating_from_score(s_fcf),
            "Data Availability": "Available" if pd.notna(s_fcf) else "Not Available",
            "Analytical Commentary": (
                f"Capex absorbs {capex_rev:.1f}% of revenue, resulting in FCF of ₹{fcf:,.1f} Cr ({fcf_margin:.1f}% of revenue)."
            ),
        })

        # 8. Data Quality & Audit Availability (verified dynamically)
        validator = DataValidator(self.loader)
        val_report = validator.run_full_validation()
        audit_df = self.loader.get_audit_reports(basis=basis)
        audit_fy = audit_df[audit_df["fiscal_year_label"] == fiscal_year] if not audit_df.empty else pd.DataFrame()

        stmt_ok = val_report["all_passed"]
        has_audit = not audit_fy.empty
        audit_opinion = str(audit_fy.iloc[0]["audit_opinion"]) if has_audit else "Not Available"
        auditor_name = str(audit_fy.iloc[0]["auditor_name"]) if has_audit else "Not Available"

        s_dq = 50.0 if stmt_ok else 0.0
        if has_audit and "UNMODIFIED" in audit_opinion.upper():
            s_dq += 50.0
        elif has_audit:
            s_dq += 20.0

        pillars.append({
            "Pillar": "Data Quality & Audit Coverage",
            "Weight": 0.10,
            "Score": s_dq,
            "Core Metric": f"Tie-Outs: {'PASS' if stmt_ok else 'FAIL'} | Audit: {audit_opinion}",
            "Threshold (Illustrative)": "100% 3-statement tie-out & audit record present",
            "Formula": "50 pts statement reconciliation + 50 pts unmodified synthetic audit record",
            "Rating": _rating_from_score(s_dq),
            "Data Availability": "Available (Synthetic Audit Record)" if has_audit else "Audit Information: Not Available",
            "Analytical Commentary": (
                f"3-statement reconciliations {'passed' if stmt_ok else 'flagged variance'}. "
                + (f"Synthetic audit table records {audit_opinion} by {auditor_name}."
                   if has_audit else "Audit Information: Not Available.")
            ),
        })

        df = pd.DataFrame(pillars)
        valid_mask = df["Score"].notna()
        if valid_mask.any():
            weights = df.loc[valid_mask, "Weight"]
            composite = float((df.loc[valid_mask, "Score"] * weights).sum() / weights.sum())
        else:
            composite = np.nan

        coverage_pct = round(float(valid_mask.mean() * 100.0), 1)
        meta = {
            "fiscal_year": fiscal_year,
            "basis": basis,
            "composite_score": round(composite, 1) if pd.notna(composite) else np.nan,
            "composite_rating": _rating_from_score(composite),
            "data_coverage_pct": coverage_pct,
            "audit_available": has_audit,
            "auditor_name": auditor_name,
            "audit_opinion": audit_opinion,
            "audit_kams": str(audit_fy.iloc[0].get("key_audit_matters", "")) if has_audit else "",
            "cagr_or_growth": growth_metric_val,
            "cfo_to_pat": cfo_pat,
        }
        return df, meta

    def get_strategic_conclusions(self, basis="STANDALONE", fiscal_year="FY2025-26"):
        """Generates strengths, watch areas, and investigation recommendations from actual KPIs."""
        scorecard_df, meta = self.generate_health_scorecard(basis=basis, fiscal_year=fiscal_year)
        r = self.ratio_engine.get_ratios_for_year(fiscal_year, basis=basis)

        strengths, watch_items, investigations = [], [], []
        if r is not None:
            if pd.notna(r["EBITDA_MARGIN"]) and r["EBITDA_MARGIN"] >= 14.0:
                strengths.append(f"**Operating Margin Resilience**: EBITDA margin is {r['EBITDA_MARGIN']:.2f}% and PAT margin is {r['NET_PROFIT_MARGIN']:.2f}% in {fiscal_year}.")
            if pd.notna(r["CFO_TO_PAT"]) and r["CFO_TO_PAT"] >= 1.0:
                strengths.append(f"**Cash Conversion Quality**: Operating Cash Flow (₹{r['OPERATING_CASH_FLOW']:,.1f} Cr) is {r['CFO_TO_PAT']:.2f}x reported PAT (₹{r['PAT']:,.1f} Cr).")
            if pd.notna(r["CURRENT_RATIO"]) and r["CURRENT_RATIO"] >= 1.33:
                strengths.append(f"**Short-Term Liquidity Buffer**: Current ratio is {r['CURRENT_RATIO']:.2f}x (Quick ratio: {r['QUICK_RATIO']:.2f}x).")
            if pd.notna(r["INTEREST_COVERAGE"]) and r["INTEREST_COVERAGE"] >= 3.0:
                strengths.append(f"**Interest Servicing Headroom**: EBIT covers finance costs {r['INTEREST_COVERAGE']:.2f}x.")

            if pd.notna(r["FREE_CASH_FLOW"]) and r["FREE_CASH_FLOW"] < 0:
                watch_items.append(f"**Negative Free Cash Flow**: Capex (₹{abs(r['CAPEX']):,.1f} Cr, {r['CAPEX_TO_REVENUE']:.1f}% of revenue) exceeds CFO, resulting in FCF of ₹{r['FREE_CASH_FLOW']:,.1f} Cr.")
                investigations.append("**Capital Expenditure Payback Review**: Inspect CWIP commissioning timelines and return on incremental invested capital.")
            if pd.notna(r["RECEIVABLE_DAYS"]) and r["RECEIVABLE_DAYS"] > 80.0:
                watch_items.append(f"**Elevated Receivable Days**: DSO stands at {r['RECEIVABLE_DAYS']:.1f} days (Cash Conversion Cycle: {r['CASH_CONVERSION_CYCLE']:.1f} days).")
                investigations.append("**Receivables Ageing Audit**: Review overdue balances and credit terms; detailed ageing subledger is currently unpopulated in the synthetic DB.")
            if pd.notna(r["DEBT_TO_EQUITY"]) and r["DEBT_TO_EQUITY"] > 0.75:
                watch_items.append(f"**Leverage Profile**: Gross Debt-to-Equity (including lease liabilities) is {r['DEBT_TO_EQUITY']:.2f}x (Gross Debt: ₹{r['GROSS_DEBT']:,.1f} Cr).")
                investigations.append("**Debt Covenant & Maturity Review**: Detailed bank covenant and maturity schedules are unpopulated in the synthetic DB and require source verification.")

        if not strengths:
            strengths.append("No pillar exceeded strong analytical thresholds in the selected period.")
        if not watch_items:
            watch_items.append("No major threshold breaches flagged for the selected period under illustrative internal thresholds.")

        investigations.append("**Subledger Disclosure Completeness**: Granular RPT transactions, lease roll-forwards, and ESOP movements are unavailable in this synthetic dump (`Disclosure Data Not Available`).")

        return {
            "strengths": strengths,
            "watch_items": watch_items,
            "investigations": investigations,
            "scorecard_df": scorecard_df,
            "meta": meta,
        }
