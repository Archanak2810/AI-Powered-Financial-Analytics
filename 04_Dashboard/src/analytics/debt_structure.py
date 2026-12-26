"""
Apex Mobility & Engineering Ltd. - Debt & Capital Structure Engine
Analyzes Gross Debt, Net Debt, Lease Liabilities, Capital Employed,
and Solvency Coverage metrics over the 5-year trajectory.
"""

import pandas as pd
import numpy as np


class DebtStructureEngine:
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_debt_profile(self, basis="STANDALONE"):
        """Returns multi-year debt composition, net debt, and capital employed."""
        bs_df = self.loader.get_balance_sheet(basis=basis)
        is_df = self.loader.get_income_statement(basis=basis)

        bs_piv = bs_df.pivot_table(index=["fiscal_year_label", "fiscal_year_number"], columns="line_item_code", values="amount").sort_values("fiscal_year_number")
        is_piv = is_df.pivot_table(index=["fiscal_year_label", "fiscal_year_number"], columns="line_item_code", values="amount").sort_values("fiscal_year_number")

        years = bs_piv.index.get_level_values("fiscal_year_label").tolist()
        debt_records = []

        for fy in years:
            r_bs = bs_piv.loc[fy].iloc[0] if isinstance(bs_piv.loc[fy], pd.DataFrame) else bs_piv.loc[fy]
            r_is = is_piv.loc[fy].iloc[0] if isinstance(is_piv.loc[fy], pd.DataFrame) else is_piv.loc[fy]

            lt_borrow = r_bs.get("BS_LONG_TERM_BORROWINGS", 0.0)
            st_borrow = r_bs.get("BS_SHORT_TERM_BORROWINGS", 0.0)
            lt_leases = r_bs.get("BS_LEASE_LIABILITIES_LT", 0.0)
            st_leases = r_bs.get("BS_LEASE_LIABILITIES_ST", 0.0)

            total_borrowings = lt_borrow + st_borrow
            total_leases = lt_leases + st_leases
            gross_debt = total_borrowings + total_leases

            cash_equiv = r_bs.get("BS_CASH_EQUIV", 0.0)
            other_bank = r_bs.get("BS_OTHER_BANK_BALANCES", 0.0)
            total_cash = cash_equiv + other_bank

            net_debt = gross_debt - total_cash
            equity = r_bs.get("BS_EQUITY", 0.0)
            share_capital = r_bs.get("BS_SHARE_CAPITAL", 0.0)
            reserves = r_bs.get("BS_RESERVES_SURPLUS", 0.0)

            total_assets = r_bs.get("BS_TOTAL_ASSETS", 0.0)
            c_liab = r_bs.get("BS_CURRENT_LIABILITIES", 0.0)
            capital_employed = total_assets - c_liab

            ebitda = r_is.get("IS_EBITDA", 0.0)
            ebit = r_is.get("IS_EBIT", 0.0)
            fin_cost = r_is.get("IS_FINANCE_COST", 0.0)

            debt_records.append({
                "Fiscal Year": fy,
                "Basis": basis,
                "Long-Term Borrowings": lt_borrow,
                "Short-Term Borrowings": st_borrow,
                "Total Borrowings": round(total_borrowings, 2),
                "Long-Term Lease Liabilities": lt_leases,
                "Short-Term Lease Liabilities": st_leases,
                "Total Lease Liabilities": round(total_leases, 2),
                "Gross Debt": round(gross_debt, 2),
                "Cash & Liquid Assets": round(total_cash, 2),
                "Net Debt": round(net_debt, 2),
                "Total Equity": equity,
                "Share Capital": share_capital,
                "Reserves & Surplus": reserves,
                "Capital Employed": round(capital_employed, 2),
                "Debt-to-Equity": round(gross_debt / equity, 2) if equity else np.nan,
                "Net Debt-to-Equity": round(net_debt / equity, 2) if equity else np.nan,
                "Net Debt-to-EBITDA": round(net_debt / ebitda, 2) if ebitda else np.nan,
                "Interest Coverage": round(ebit / fin_cost, 2) if fin_cost else np.nan
            })

        return pd.DataFrame(debt_records)
