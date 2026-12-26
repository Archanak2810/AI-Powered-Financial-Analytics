"""
Apex Mobility & Engineering Ltd. - Working Capital Analysis Engine
Computes Net Working Capital (NWC), Operating Working Capital (OWC),
and the complete Working Capital Cycle (Debtor, Inventory, Creditor, CCC).
"""

import pandas as pd
import numpy as np


class WorkingCapitalEngine:
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_working_capital_breakdown(self, basis="STANDALONE"):
        """Returns multi-year working capital components and days."""
        is_df = self.loader.get_income_statement(basis=basis)
        bs_df = self.loader.get_balance_sheet(basis=basis)

        is_piv = is_df.pivot_table(index=["fiscal_year_label", "fiscal_year_number"], columns="line_item_code", values="amount").sort_values("fiscal_year_number")
        bs_piv = bs_df.pivot_table(index=["fiscal_year_label", "fiscal_year_number"], columns="line_item_code", values="amount").sort_values("fiscal_year_number")

        years = is_piv.index.get_level_values("fiscal_year_label").tolist()
        wc_records = []

        for idx, fy in enumerate(years):
            r_is = is_piv.loc[fy].iloc[0] if isinstance(is_piv.loc[fy], pd.DataFrame) else is_piv.loc[fy]
            r_bs = bs_piv.loc[fy].iloc[0] if isinstance(bs_piv.loc[fy], pd.DataFrame) else bs_piv.loc[fy]

            prior_bs = None
            if idx > 0:
                prev_fy = years[idx - 1]
                prior_bs = bs_piv.loc[prev_fy].iloc[0] if isinstance(bs_piv.loc[prev_fy], pd.DataFrame) else bs_piv.loc[prev_fy]

            c_assets = r_bs.get("BS_CURRENT_ASSETS", 0.0)
            c_liab = r_bs.get("BS_CURRENT_LIABILITIES", 0.0)
            nwc = c_assets - c_liab

            inventory = r_bs.get("BS_INVENTORY", 0.0)
            receivables = r_bs.get("BS_TRADE_RECEIVABLES", 0.0)
            payables = r_bs.get("BS_TRADE_PAYABLES", 0.0)
            cash_equiv = r_bs.get("BS_CASH_EQUIV", 0.0)
            other_bank = r_bs.get("BS_OTHER_BANK_BALANCES", 0.0)
            st_loans = r_bs.get("BS_SHORT_TERM_LOANS_ADVANCES", 0.0)
            other_ca = r_bs.get("BS_OTHER_CURRENT_ASSETS", 0.0)

            st_borrow = r_bs.get("BS_SHORT_TERM_BORROWINGS", 0.0)
            st_leases = r_bs.get("BS_LEASE_LIABILITIES_ST", 0.0)
            provisions = r_bs.get("BS_CURRENT_PROVISIONS", 0.0)
            other_cl = r_bs.get("BS_OTHER_CURRENT_LIABILITIES", 0.0)

            owc = receivables + inventory - payables

            rev_ops = r_is.get("IS_REVENUE_OPS", 1.0)
            cogs = r_is.get("IS_COGS", 1.0)

            # Days
            inv_days = (inventory / cogs) * 365 if cogs else 0.0
            rec_days = (receivables / rev_ops) * 365 if rev_ops else 0.0
            pay_days = (payables / cogs) * 365 if cogs else 0.0
            ccc = inv_days + rec_days - pay_days

            wc_records.append({
                "Fiscal Year": fy,
                "Basis": basis,
                "Current Assets": c_assets,
                "Current Liabilities": c_liab,
                "Net Working Capital (NWC)": round(nwc, 2),
                "Operating Working Capital (OWC)": round(owc, 2),
                "Inventories": inventory,
                "Trade Receivables": receivables,
                "Trade Payables": payables,
                "Cash & Bank Balances": round(cash_equiv + other_bank, 2),
                "Short Term Borrowings": st_borrow,
                "Inventory Days": round(inv_days, 1),
                "Receivable Days": round(rec_days, 1),
                "Payable Days": round(pay_days, 1),
                "Cash Conversion Cycle (Days)": round(ccc, 1),
                "Current Ratio": round(c_assets / c_liab, 2) if c_liab else np.nan,
                "Quick Ratio": round((c_assets - inventory) / c_liab, 2) if c_liab else np.nan
            })

        return pd.DataFrame(wc_records)
