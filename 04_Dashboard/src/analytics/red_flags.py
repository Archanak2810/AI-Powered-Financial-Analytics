"""
Apex Mobility & Engineering Ltd. - Unified Rule-Driven Red Flag Engine
Evaluates screening indicators from red_flag_analysis.red_flag_rules using the
authoritative RatioEngine (exact parity with 03_KPI_Queries/red_flag_detection.sql).
Also reports explicit data-availability status for unpopulated disclosure subledgers.

Note: A threshold breach is an investigation indicator, NOT proof of fraud,
misstatement, or financial misconduct.
"""

import numpy as np
import pandas as pd
from src.analytics.ratios import RatioEngine


CATEGORY_MAP = {
    "REVENUE_GROWTH": "Revenue & Profitability Risks",
    "GROSS_PROFIT_MARGIN": "Revenue & Profitability Risks",
    "EBITDA_MARGIN": "Revenue & Profitability Risks",
    "NET_PROFIT_MARGIN": "Revenue & Profitability Risks",
    "CURRENT_RATIO": "Liquidity Risks",
    "QUICK_RATIO": "Liquidity Risks",
    "CASH_RATIO": "Liquidity Risks",
    "DEBT_TO_EQUITY": "Leverage & Solvency Risks",
    "DEBT_TO_ASSETS": "Leverage & Solvency Risks",
    "INTEREST_COVERAGE": "Leverage & Solvency Risks",
    "INVENTORY_TURNOVER": "Working Capital Risks",
    "RECEIVABLE_DAYS": "Working Capital Risks",
    "PAYABLE_DAYS": "Working Capital Risks",
    "CASH_CONVERSION_CYCLE": "Working Capital Risks",
    "RETURN_ON_EQUITY": "Revenue & Profitability Risks",
}


class RedFlagEngine:
    def __init__(self, data_loader):
        self.loader = data_loader
        self.ratio_engine = RatioEngine(data_loader)

    @staticmethod
    def _eval_op(val, op, thr):
        if pd.isna(val) or pd.isna(thr):
            return "INSUFFICIENT_DATA"
        if op == "<":
            return "TRIGGERED" if val < thr else "NOT_TRIGGERED"
        if op == "<=":
            return "TRIGGERED" if val <= thr else "NOT_TRIGGERED"
        if op == ">":
            return "TRIGGERED" if val > thr else "NOT_TRIGGERED"
        if op == ">=":
            return "TRIGGERED" if val >= thr else "NOT_TRIGGERED"
        return "INSUFFICIENT_DATA"

    def evaluate_comprehensive_red_flags(self, fiscal_year="FY2025-26", basis="STANDALONE"):
        """
        Evaluates all active rules from red_flag_analysis.red_flag_rules for the given
        fiscal_year and basis, plus supplemental Cash Flow & Disclosure availability checks.
        """
        rules_df = self.loader.read_table("red_flag_analysis", "red_flag_rules")
        ratios_df = self.ratio_engine.get_all_ratios(basis=basis)
        sel = ratios_df[ratios_df["Fiscal Year"] == fiscal_year]
        if sel.empty:
            return pd.DataFrame()
        r = sel.iloc[0]

        records = []
        if not rules_df.empty:
            if "active_flag" in rules_df.columns:
                mask = rules_df["active_flag"].astype(str).str.strip().str.lower().isin(["true", "t", "1", "yes"])
                active_rules = rules_df[mask]
            else:
                active_rules = rules_df
            for _, rule in active_rules.iterrows():
                m_code = rule["metric_code"]
                m_val = r[m_code] if m_code in r.index else np.nan
                op = str(rule["comparison_operator"]).strip()
                thr = float(rule["threshold_value"])
                raw_sev = str(rule["severity"]).upper()
                sev = "HIGH" if raw_sev == "CRITICAL" else raw_sev
                flag_status = self._eval_op(m_val, op, thr)

                records.append({
                    "Rule ID": rule["rule_code"],
                    "Risk Category": CATEGORY_MAP.get(m_code, "Financial Ratios"),
                    "Rule Name": rule["rule_name"],
                    "Fiscal Year": fiscal_year,
                    "Reporting Basis": basis,
                    "Metric Code": m_code,
                    "Actual Value": round(float(m_val), 4) if pd.notna(m_val) else None,
                    "Condition": f"{op} {thr}",
                    "Severity": sev,
                    "Status": flag_status,
                    "Triggered": flag_status == "TRIGGERED",
                    "Explanation": rule["rule_description"],
                    "Recommended Investigation": rule["applicability_notes"],
                })

        # Supplemental Cash Flow & Capex check (transparently computed from statement lines)
        cfo_pat = r.get("CFO_TO_PAT", np.nan)
        cfo_status = "TRIGGERED" if (pd.notna(cfo_pat) and cfo_pat < 1.0) else ("NOT_TRIGGERED" if pd.notna(cfo_pat) else "INSUFFICIENT_DATA")
        records.append({
            "Rule ID": "RF_CFO_BELOW_PAT",
            "Risk Category": "Cash Flow Risks",
            "Rule Name": "Operating Cash Flow Below PAT",
            "Fiscal Year": fiscal_year,
            "Reporting Basis": basis,
            "Metric Code": "CFO_TO_PAT",
            "Actual Value": round(float(cfo_pat), 4) if pd.notna(cfo_pat) else None,
            "Condition": "< 1.0",
            "Severity": "MEDIUM",
            "Status": cfo_status,
            "Triggered": cfo_status == "TRIGGERED",
            "Explanation": "Operating cash flow is lower than reported Profit After Tax (accrual divergence indicator).",
            "Recommended Investigation": "Review working capital absorption and non-cash revenue accruals.",
        })

        fcf = r.get("FREE_CASH_FLOW", np.nan)
        fcf_status = "TRIGGERED" if (pd.notna(fcf) and fcf < 0.0) else ("NOT_TRIGGERED" if pd.notna(fcf) else "INSUFFICIENT_DATA")
        records.append({
            "Rule ID": "RF_NEGATIVE_FCF",
            "Risk Category": "Cash Flow Risks",
            "Rule Name": "Negative Free Cash Flow",
            "Fiscal Year": fiscal_year,
            "Reporting Basis": basis,
            "Metric Code": "FREE_CASH_FLOW",
            "Actual Value": round(float(fcf), 2) if pd.notna(fcf) else None,
            "Condition": "< 0.0",
            "Severity": "LOW",
            "Status": fcf_status,
            "Triggered": fcf_status == "TRIGGERED",
            "Explanation": "Capital expenditure exceeds operating cash flow, requiring external funding or cash drawdown.",
            "Recommended Investigation": "Assess growth capex payback, CWIP commissioning milestones, and funding mix.",
        })

        # Subledger Disclosure Availability Indicators (honest reporting when subledgers are empty)
        for rule_id, cat, name, schema, tbl in [
            ("RF_DISC_RPT", "Related-Party Risks", "Related-Party Transaction Ledger", "related_parties", "related_party_transactions"),
            ("RF_DISC_LEASE", "Lease & ESOP Disclosure Risks", "Granular Lease Contract Schedule", "leases_derivatives", "lease_disclosures"),
            ("RF_DISC_ESOP", "Lease & ESOP Disclosure Risks", "ESOP Annual Grant/Exercise Movements", "equity_esop", "esop_annual_movements"),
        ]:
            df_sub = self.loader.read_table(schema, tbl)
            has_data = df_sub is not None and not df_sub.empty
            records.append({
                "Rule ID": rule_id,
                "Risk Category": cat,
                "Rule Name": name,
                "Fiscal Year": fiscal_year,
                "Reporting Basis": basis,
                "Metric Code": f"{schema}.{tbl}",
                "Actual Value": len(df_sub) if has_data else "Disclosure Data Not Available",
                "Condition": "Subledger rows > 0",
                "Severity": "INFORMATIONAL",
                "Status": "NOT_TRIGGERED" if has_data else "INSUFFICIENT_DATA",
                "Triggered": False,
                "Explanation": f"Granular subledger {schema}.{tbl} is {'populated' if has_data else 'unpopulated in the synthetic dataset'}.",
                "Recommended Investigation": "Disclosure Data Not Available — obtain detailed statutory notes before concluding.",
            })

        return pd.DataFrame(records)

    def get_summary_risk_metrics(self, fiscal_year="FY2025-26", basis="STANDALONE"):
        """Returns summary counts and DataFrame for Tab 6."""
        df = self.evaluate_comprehensive_red_flags(fiscal_year=fiscal_year, basis=basis)
        if df.empty:
            return {
                "Total Rules": 0, "Triggered Count": 0, "High Count": 0,
                "Medium Count": 0, "Low Count": 0, "Insufficient Data Count": 0,
                "Overall Rating": "INSUFFICIENT DATA",
            }, df

        trig = df[df["Triggered"] == True]
        high_c = int((trig["Severity"] == "HIGH").sum())
        med_c = int((trig["Severity"] == "MEDIUM").sum())
        low_c = int((trig["Severity"] == "LOW").sum())
        insuff_c = int((df["Status"] == "INSUFFICIENT_DATA").sum())
        trig_c = len(trig)

        if high_c >= 2:
            rating = "ELEVATED INVESTIGATION PRIORITY"
        elif high_c == 1 or med_c >= 2:
            rating = "MODERATE WATCHLIST"
        else:
            rating = "LOW SCREENING FLAGS"

        return {
            "Total Rules": len(df),
            "Triggered Count": trig_c,
            "High Count": high_c,
            "Medium Count": med_c,
            "Low Count": low_c,
            "Insufficient Data Count": insuff_c,
            "Overall Rating": rating,
        }, df

    def get_5year_red_flag_trend(self, basis="STANDALONE"):
        """Computes triggered rule counts by severity across all 5 fiscal years."""
        years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
        trend = []
        for fy in years:
            df = self.evaluate_comprehensive_red_flags(fiscal_year=fy, basis=basis)
            trig = df[df["Triggered"] == True] if not df.empty else pd.DataFrame()
            trend.append({
                "Fiscal Year": fy,
                "High Severity": int((trig["Severity"] == "HIGH").sum()) if not trig.empty else 0,
                "Medium Severity": int((trig["Severity"] == "MEDIUM").sum()) if not trig.empty else 0,
                "Low Severity": int((trig["Severity"] == "LOW").sum()) if not trig.empty else 0,
            })
        return pd.DataFrame(trend)

