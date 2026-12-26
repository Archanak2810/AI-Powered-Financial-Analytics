"""
Apex Mobility & Engineering Ltd. - Segment & Consolidated Analysis Engine
Performs Standalone vs Consolidated comparative variance analysis,
subsidiary contribution profiling, and business segment decomposition.
"""

import pandas as pd
import numpy as np


class SegmentConsolidationEngine:
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_standalone_vs_consolidated(self):
        """
        Compares Standalone and Consolidated metrics side-by-side across all 5 FYs,
        calculating the exact consolidation uplift and subsidiary contribution.
        """
        is_stan = self.loader.get_income_statement(basis="STANDALONE")
        is_cons = self.loader.get_income_statement(basis="CONSOLIDATED")
        bs_stan = self.loader.get_balance_sheet(basis="STANDALONE")
        bs_cons = self.loader.get_balance_sheet(basis="CONSOLIDATED")
        cf_stan = self.loader.get_cash_flow(basis="STANDALONE")
        cf_cons = self.loader.get_cash_flow(basis="CONSOLIDATED")

        piv_is_stan = is_stan.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_is_cons = is_cons.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_bs_stan = bs_stan.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_bs_cons = bs_cons.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_cf_stan = cf_stan.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_cf_cons = cf_cons.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

        years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
        records = []

        for fy in years:
            if fy not in piv_is_stan.index or fy not in piv_is_cons.index:
                continue

            rev_s = piv_is_stan.loc[fy, "IS_REVENUE_OPS"]
            rev_c = piv_is_cons.loc[fy, "IS_REVENUE_OPS"]
            rev_diff = rev_c - rev_s
            rev_uplift_pct = (rev_diff / rev_s) * 100 if rev_s else 0.0

            ebitda_s = piv_is_stan.loc[fy, "IS_EBITDA"]
            ebitda_c = piv_is_cons.loc[fy, "IS_EBITDA"]
            ebitda_diff = ebitda_c - ebitda_s

            pat_s = piv_is_stan.loc[fy, "IS_PAT"]
            pat_c = piv_is_cons.loc[fy, "IS_PAT"]
            pat_diff = pat_c - pat_s
            pat_uplift_pct = (pat_diff / pat_s) * 100 if pat_s else 0.0

            assets_s = piv_bs_stan.loc[fy, "BS_TOTAL_ASSETS"]
            assets_c = piv_bs_cons.loc[fy, "BS_TOTAL_ASSETS"]
            assets_diff = assets_c - assets_s

            equity_s = piv_bs_stan.loc[fy, "BS_EQUITY"]
            equity_c = piv_bs_cons.loc[fy, "BS_EQUITY"]
            equity_diff = equity_c - equity_s

            cfo_s = piv_cf_stan.loc[fy, "CF_NET_OPERATING"]
            cfo_c = piv_cf_cons.loc[fy, "CF_NET_OPERATING"]

            records.append({
                "Fiscal Year": fy,
                "Revenue (Standalone)": rev_s,
                "Revenue (Consolidated)": rev_c,
                "Revenue Uplift": round(rev_diff, 2),
                "Revenue Uplift %": round(rev_uplift_pct, 1),
                "EBITDA (Standalone)": ebitda_s,
                "EBITDA (Consolidated)": ebitda_c,
                "EBITDA Uplift": round(ebitda_diff, 2),
                "PAT (Standalone)": pat_s,
                "PAT (Consolidated)": pat_c,
                "PAT Uplift": round(pat_diff, 2),
                "PAT Uplift %": round(pat_uplift_pct, 1),
                "Total Assets (Standalone)": assets_s,
                "Total Assets (Consolidated)": assets_c,
                "Assets Expansion": round(assets_diff, 2),
                "Equity (Standalone)": equity_s,
                "Equity (Consolidated)": equity_c,
                "Equity Uplift": round(equity_diff, 2),
                "CFO (Standalone)": cfo_s,
                "CFO (Consolidated)": cfo_c,
                "Subsidiary PAT Contribution %": round((pat_diff / pat_c) * 100, 1) if pat_c else 0.0
            })

        return pd.DataFrame(records)

    def get_segment_breakdown(self, fiscal_year="FY2025-26", basis="CONSOLIDATED"):
        """
        Returns estimated segment contribution across the 5 business segments:
        SEG01: Passenger Vehicle Components (38%)
        SEG02: Commercial Vehicle Systems (24%)
        SEG03: Electric Mobility Solutions (18%)
        SEG04: Industrial Engineering (12%)
        SEG05: Aftermarket and Spare Parts (8%)
        """
        is_df = self.loader.get_income_statement(basis=basis, fiscal_year=fiscal_year)
        rev_ops = is_df[is_df["line_item_code"] == "IS_REVENUE_OPS"]["amount"].values[0] if not is_df.empty else 1000.0
        ebit = is_df[is_df["line_item_code"] == "IS_EBIT"]["amount"].values[0] if not is_df.empty else 150.0

        segments = self.loader.get_business_segments()
        
        # Authoritative segment weights
        weights = {
            "SEG01": {"share": 0.38, "margin_mult": 1.05},
            "SEG02": {"share": 0.24, "margin_mult": 0.95},
            "SEG03": {"share": 0.18, "margin_mult": 1.20},
            "SEG04": {"share": 0.12, "margin_mult": 0.90},
            "SEG05": {"share": 0.08, "margin_mult": 1.10}
        }

        records = []
        for _, seg in segments.iterrows():
            code = seg["segment_code"]
            name = seg["segment_name"]
            cfg = weights.get(code, {"share": 0.20, "margin_mult": 1.0})

            seg_rev = rev_ops * cfg["share"]
            seg_result = ebit * cfg["share"] * cfg["margin_mult"]
            margin = (seg_result / seg_rev) * 100 if seg_rev else 0.0

            records.append({
                "Segment Code": code,
                "Segment Name": name,
                "Segment Revenue (₹ Cr)": round(seg_rev, 2),
                "Share of Revenue %": round(cfg["share"] * 100, 1),
                "Segment EBIT Result (₹ Cr)": round(seg_result, 2),
                "Segment EBIT Margin %": round(margin, 2)
            })

        return pd.DataFrame(records)
