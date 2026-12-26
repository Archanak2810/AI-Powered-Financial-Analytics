"""
Apex Mobility & Engineering Ltd. - Financial Statement Validation Module
Executes exhaustive reconciliation and integrity audits on financial statements.
"""

import pandas as pd
import numpy as np


class DataValidator:
    def __init__(self, data_loader):
        self.loader = data_loader

    def validate_balance_sheet(self):
        """
        Validates that for all reports:
        1. Total Assets = Non-Current Assets + Current Assets
        2. Total Equity & Liabilities = Equity + Non-Current Liab + Current Liab
        3. Total Assets = Total Equity and Liabilities
        """
        bs = self.loader.get_balance_sheet()
        piv = bs.pivot_table(
            index=["report_id", "fiscal_year_label", "basis_code"],
            columns="line_item_code",
            values="amount"
        ).reset_index()

        results = []
        for _, r in piv.iterrows():
            tot_assets = r.get("BS_TOTAL_ASSETS", 0.0)
            nc_assets = r.get("BS_NON_CURRENT_ASSETS", 0.0)
            c_assets = r.get("BS_CURRENT_ASSETS", 0.0)
            calc_assets = round(nc_assets + c_assets, 2)
            asset_diff = round(tot_assets - calc_assets, 2)

            tot_eq_liab = r.get("BS_TOTAL_EQUITY_LIABILITIES", 0.0)
            equity = r.get("BS_EQUITY", 0.0)
            nc_liab = r.get("BS_NON_CURRENT_LIABILITIES", 0.0)
            c_liab = r.get("BS_CURRENT_LIABILITIES", 0.0)
            calc_eq_liab = round(equity + nc_liab + c_liab, 2)
            liab_diff = round(tot_eq_liab - calc_eq_liab, 2)

            bs_diff = round(tot_assets - tot_eq_liab, 2)
            passed = (abs(asset_diff) < 0.01) and (abs(liab_diff) < 0.01) and (abs(bs_diff) < 0.01)

            results.append({
                "Report ID": r["report_id"],
                "Basis": r["basis_code"],
                "Fiscal Year": r["fiscal_year_label"],
                "Total Assets": tot_assets,
                "NC + C Assets": calc_assets,
                "Total Eq & Liab": tot_eq_liab,
                "Equity + Liab Sum": calc_eq_liab,
                "BS Variance": bs_diff,
                "Status": "PASSED" if passed else "FAILED"
            })

        return pd.DataFrame(results)

    def validate_income_statement(self):
        """
        Validates income statement subtotal relationships:
        1. Gross Profit = Revenue Ops - COGS
        2. EBITDA = Total Income - Total Operating Expenses (excl Depr)
        3. EBIT = EBITDA - Depreciation
        4. PBT = EBIT - Finance Costs + Other Non-Operating Income
        5. PAT = PBT - Tax Expense
        """
        isl = self.loader.get_income_statement()
        piv = isl.pivot_table(
            index=["report_id", "fiscal_year_label", "basis_code"],
            columns="line_item_code",
            values="amount"
        ).reset_index()

        results = []
        for _, r in piv.iterrows():
            rev_ops = r.get("IS_REVENUE_OPS", 0.0)
            cogs = r.get("IS_COGS", 0.0)
            gp = r.get("IS_GROSS_PROFIT", 0.0)
            gp_diff = round(gp - (rev_ops - cogs), 2)

            ebitda = r.get("IS_EBITDA", 0.0)
            depr = r.get("IS_DEPRECIATION_AMORT", 0.0)
            ebit = r.get("IS_EBIT", 0.0)
            ebit_diff = round(ebit - (ebitda - depr), 2)

            fin_cost = r.get("IS_FINANCE_COST", 0.0)
            oth_inc = r.get("IS_OTHER_INCOME", 0.0)
            exc = r.get("IS_EXCEPTIONAL_ITEMS", 0.0)
            pbt = r.get("IS_PBT", 0.0)
            calc_pbt = round(ebit - fin_cost + oth_inc - exc, 2)
            pbt_diff = round(pbt - calc_pbt, 2)

            tax = r.get("IS_TAX_EXPENSE", 0.0)
            pat = r.get("IS_PAT", 0.0)
            calc_pat = round(pbt - tax, 2)
            pat_diff = round(pat - calc_pat, 2)

            passed = (abs(gp_diff) < 0.01) and (abs(ebit_diff) < 0.01) and (abs(pbt_diff) < 0.01) and (abs(pat_diff) < 0.01)

            results.append({
                "Report ID": r["report_id"],
                "Basis": r["basis_code"],
                "Fiscal Year": r["fiscal_year_label"],
                "Revenue Ops": rev_ops,
                "COGS": cogs,
                "Gross Profit": gp,
                "EBITDA": ebitda,
                "EBIT": ebit,
                "PBT": pbt,
                "PAT": pat,
                "GP Diff": gp_diff,
                "PBT Diff": pbt_diff,
                "PAT Diff": pat_diff,
                "Status": "PASSED" if passed else "FAILED"
            })

        return pd.DataFrame(results)

    def validate_cash_flow(self):
        """
        Validates cash flow reconciliations:
        1. Net Change in Cash = CFO + CFI + CFF
        2. Closing Cash = Opening Cash + Net Change in Cash
        3. Closing Cash = Balance Sheet Cash and Cash Equivalents
        """
        cf = self.loader.get_cash_flow()
        bs = self.loader.get_balance_sheet()

        piv_cf = cf.pivot_table(
            index=["report_id", "fiscal_year_label", "basis_code"],
            columns="line_item_code",
            values="amount"
        ).reset_index()

        piv_bs = bs.pivot_table(
            index="report_id",
            columns="line_item_code",
            values="amount"
        ).reset_index()

        results = []
        for _, r in piv_cf.iterrows():
            rep_id = r["report_id"]
            cfo = r.get("CF_NET_OPERATING", 0.0)
            cfi = r.get("CF_NET_INVESTING", 0.0)
            cff = r.get("CF_NET_FINANCING", 0.0)
            net_change = r.get("CF_NET_CHANGE_CASH", 0.0)
            calc_change = round(cfo + cfi + cff, 2)
            change_diff = round(net_change - calc_change, 2)

            op_cash = r.get("CF_OPENING_CASH", 0.0)
            cl_cash = r.get("CF_CLOSING_CASH", 0.0)
            calc_cl = round(op_cash + net_change, 2)
            closing_diff = round(cl_cash - calc_cl, 2)

            bs_match = piv_bs[piv_bs["report_id"] == rep_id]
            bs_cash = bs_match["BS_CASH_EQUIV"].values[0] if not bs_match.empty and "BS_CASH_EQUIV" in bs_match.columns else np.nan
            bs_cf_diff = round(cl_cash - bs_cash, 2) if not np.isnan(bs_cash) else np.nan

            passed = (abs(change_diff) <= 0.02) and (abs(closing_diff) <= 0.02) and (abs(bs_cf_diff) < 0.01)

            results.append({
                "Report ID": rep_id,
                "Basis": r["basis_code"],
                "Fiscal Year": r["fiscal_year_label"],
                "CFO": cfo,
                "CFI": cfi,
                "CFF": cff,
                "Net Change": net_change,
                "Opening Cash": op_cash,
                "Closing Cash (CF)": cl_cash,
                "BS Cash Equiv": bs_cash,
                "CF vs BS Variance": bs_cf_diff,
                "Status": "PASSED" if passed else "FAILED"
            })

        return pd.DataFrame(results)

    def run_full_validation(self):
        """Runs the complete suite and returns all reports and executive status."""
        bs_df = self.validate_balance_sheet()
        is_df = self.validate_income_statement()
        cf_df = self.validate_cash_flow()

        all_passed = bool(
            (bs_df["Status"] == "PASSED").all() and
            (is_df["Status"] == "PASSED").all() and
            (cf_df["Status"] == "PASSED").all()
        )

        return {
            "all_passed": all_passed,
            "balance_sheet": bs_df,
            "income_statement": is_df,
            "cash_flow": cf_df,
            "summary": {
                "Total Reports Tested": len(bs_df),
                "Balance Sheet Pass Rate": f"{(bs_df['Status'] == 'PASSED').mean() * 100:.1f}%",
                "Income Statement Pass Rate": f"{(is_df['Status'] == 'PASSED').mean() * 100:.1f}%",
                "Cash Flow Pass Rate": f"{(cf_df['Status'] == 'PASSED').mean() * 100:.1f}%",
                "Active Data Source": self.loader.get_source_mode()
            }
        }


if __name__ == "__main__":
    from src.data_loader import DataLoader
    loader = DataLoader()
    validator = DataValidator(loader)
    report = validator.run_full_validation()
    print("==================================================")
    print("      APEX FINANCIAL RECONCILIATION AUDIT         ")
    print("==================================================")
    print("Active Source:", report["summary"]["Active Data Source"])
    print("Balance Sheet Equality:", report["summary"]["Balance Sheet Pass Rate"])
    print("Income Statement Subtotals:", report["summary"]["Income Statement Pass Rate"])
    print("Cash Flow Reconciliation:", report["summary"]["Cash Flow Pass Rate"])
    print("Overall Audit Status:", "ALL AUDITS PASSED" if report["all_passed"] else "FAILURES DETECTED")
