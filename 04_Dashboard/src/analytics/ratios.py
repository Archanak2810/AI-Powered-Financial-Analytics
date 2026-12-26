"""
Apex Mobility & Engineering Ltd. - Authoritative Financial Ratio Engine
=======================================================================
Single source of truth for every KPI shown on the dashboard. The SQL files in
03_KPI_Queries/ implement exactly the same formulas (see 05_Documentation/kpi_dictionary.md)
and are reconciled against this engine by scripts/run_sql_python_parity.py.

Methodology rules (applied identically in SQL and Python):
  * Flow-to-balance ratios (ROE, ROA, ROCE, turnovers, DSO/DIO/DPO) use AVERAGE balances:
        average = (opening balance + closing balance) / 2
    - Opening balance = prior fiscal-year closing balance of the same reporting basis.
    - For the first year (FY2021-22) the opening balance is read from
      financial_statements.stage_4d3_opening_balance_schedule (FY2020-21 closing).
      Those opening values are SYNTHETIC carried-back assumptions (documented limitation).
    - If no opening balance exists, the closing balance is used and the KPI is flagged
      in the 'Opening Balance Source' column as 'CLOSING_ONLY'.
  * Stock-to-stock ratios (Current, Quick, Cash, Debt/Equity, Debt/Assets, Equity Multiplier)
    use CLOSING balances.
  * Gross Debt = Long-term borrowings + Short-term borrowings + Lease liabilities (LT + ST).
  * Net Debt   = Gross Debt - (Cash & cash equivalents + Other bank balances).
  * Capital Employed = Total Assets - Current Liabilities.
  * EBITDA / EBIT / PAT are the reported statement line items (IS_EBITDA, IS_EBIT, IS_PAT);
    their arithmetic is verified separately by the data-quality framework.
  * Free Cash Flow = Net operating cash flow - |Capital expenditure|.
"""

import numpy as np
import pandas as pd

# Balance-sheet items that need an opening balance for averaging
AVERAGED_ITEMS = [
    "BS_TOTAL_ASSETS", "BS_EQUITY", "BS_INVENTORY", "BS_TRADE_RECEIVABLES",
    "BS_TRADE_PAYABLES", "BS_CURRENT_LIABILITIES",
]


def _div(num, den, scale=1.0):
    """Safe division returning NaN when inputs are missing or denominator is zero."""
    try:
        if num is None or den is None or pd.isna(num) or pd.isna(den) or den == 0:
            return np.nan
        return (num / den) * scale
    except Exception:
        return np.nan


class RatioEngine:
    def __init__(self, data_loader):
        self.loader = data_loader

    # ------------------------------------------------------------------
    # Data preparation
    # ------------------------------------------------------------------
    @staticmethod
    def _pivot(df):
        if df is None or df.empty:
            return pd.DataFrame()
        return (df.pivot_table(index=["fiscal_year_label", "fiscal_year_number"],
                               columns="line_item_code", values="amount", aggfunc="sum")
                  .sort_index(level="fiscal_year_number"))

    def get_statement_matrix(self, basis="STANDALONE"):
        """Returns one wide row per fiscal year containing all IS, BS and CF line items."""
        is_p = self._pivot(self.loader.get_income_statement(basis=basis))
        bs_p = self._pivot(self.loader.get_balance_sheet(basis=basis))
        cf_p = self._pivot(self.loader.get_cash_flow(basis=basis))
        wide = pd.concat([is_p, bs_p, cf_p], axis=1)
        wide = wide.reset_index().sort_values("fiscal_year_number").reset_index(drop=True)
        return wide

    def get_opening_balances(self, basis="STANDALONE"):
        """Opening balances for the first reported year (synthetic FY2020-21 closing)."""
        ob = self.loader.read_table("financial_statements", "stage_4d3_opening_balance_schedule")
        if ob is None or ob.empty:
            return {}
        ob = ob[ob["basis_code"] == basis]
        return dict(zip(ob["line_item_code"], ob["amount"]))

    # ------------------------------------------------------------------
    # KPI calculation
    # ------------------------------------------------------------------
    def get_all_ratios(self, basis="STANDALONE", rounded=True):
        wide = self.get_statement_matrix(basis)
        if wide.empty:
            return pd.DataFrame()
        opening = self.get_opening_balances(basis)

        rows = []
        prev = None
        for _, r in wide.iterrows():
            g = lambda code, default=np.nan: r.get(code, default) if pd.notna(r.get(code, np.nan)) else default

            # Opening balances
            open_vals, open_source = {}, "PRIOR_YEAR_CLOSING"
            for item in AVERAGED_ITEMS:
                if prev is not None and pd.notna(prev.get(item, np.nan)):
                    open_vals[item] = prev[item]
                elif item in opening and pd.notna(opening[item]):
                    open_vals[item] = opening[item]
                    open_source = "OPENING_SCHEDULE_SYNTHETIC"
                else:
                    open_vals[item] = g(item)
                    open_source = "CLOSING_ONLY"

            avg = lambda item: (g(item) + open_vals[item]) / 2

            revenue = g("IS_REVENUE_OPS")
            cogs = g("IS_COGS")
            gross_profit = g("IS_GROSS_PROFIT")
            ebitda = g("IS_EBITDA")
            ebit = g("IS_EBIT")
            pat = g("IS_PAT")
            fin_cost = g("IS_FINANCE_COST")

            total_assets = g("BS_TOTAL_ASSETS")
            equity = g("BS_EQUITY")
            cur_assets = g("BS_CURRENT_ASSETS")
            cur_liab = g("BS_CURRENT_LIABILITIES")
            inventory = g("BS_INVENTORY")
            receivables = g("BS_TRADE_RECEIVABLES")
            payables = g("BS_TRADE_PAYABLES")
            cash_total = g("BS_CASH_EQUIV", 0.0) + g("BS_OTHER_BANK_BALANCES", 0.0)
            gross_debt = (g("BS_LONG_TERM_BORROWINGS", 0.0) + g("BS_SHORT_TERM_BORROWINGS", 0.0)
                          + g("BS_LEASE_LIABILITIES_LT", 0.0) + g("BS_LEASE_LIABILITIES_ST", 0.0))
            net_debt = gross_debt - cash_total

            avg_assets = avg("BS_TOTAL_ASSETS")
            avg_equity = avg("BS_EQUITY")
            avg_inventory = avg("BS_INVENTORY")
            avg_receivables = avg("BS_TRADE_RECEIVABLES")
            avg_payables = avg("BS_TRADE_PAYABLES")
            avg_cap_employed = ((total_assets - cur_liab)
                                + (open_vals["BS_TOTAL_ASSETS"] - open_vals["BS_CURRENT_LIABILITIES"])) / 2

            cfo = g("CF_NET_OPERATING")
            cfi = g("CF_NET_INVESTING")
            cff = g("CF_NET_FINANCING")
            capex = g("CF_CAPEX")
            fcf = cfo - abs(capex) if pd.notna(cfo) and pd.notna(capex) else np.nan

            inv_turn = _div(cogs, avg_inventory)
            rec_turn = _div(revenue, avg_receivables)
            pay_turn = _div(cogs, avg_payables)
            dio = _div(avg_inventory * 365, cogs)
            dso = _div(avg_receivables * 365, revenue)
            dpo = _div(avg_payables * 365, cogs)
            ccc = dio + dso - dpo if not any(pd.isna([dio, dso, dpo])) else np.nan

            npm = _div(pat, revenue, 100)
            asset_turn = _div(revenue, avg_assets)
            eq_mult_avg = _div(avg_assets, avg_equity)

            prev_rev = prev.get("IS_REVENUE_OPS", np.nan) if prev is not None else np.nan
            prev_pat = prev.get("IS_PAT", np.nan) if prev is not None else np.nan

            rows.append({
                "Fiscal Year": r["fiscal_year_label"],
                "fiscal_year_number": int(r["fiscal_year_number"]),
                "Basis": basis,
                "Opening Balance Source": open_source,
                # Absolute values (INR Crore)
                "REVENUE": revenue, "EBITDA": ebitda, "EBIT": ebit, "PAT": pat,
                "OPERATING_CASH_FLOW": cfo, "INVESTING_CASH_FLOW": cfi, "FINANCING_CASH_FLOW": cff,
                "CAPEX": capex, "FREE_CASH_FLOW": fcf,
                "GROSS_DEBT": gross_debt, "NET_DEBT": net_debt,
                "WORKING_CAPITAL": cur_assets - cur_liab,
                "CAPITAL_EMPLOYED": total_assets - cur_liab,
                # Growth
                "REVENUE_GROWTH": _div(revenue - prev_rev, abs(prev_rev), 100) if pd.notna(prev_rev) else np.nan,
                "PAT_GROWTH": _div(pat - prev_pat, abs(prev_pat), 100) if pd.notna(prev_pat) else np.nan,
                # Profitability
                "GROSS_PROFIT_MARGIN": _div(gross_profit, revenue, 100),
                "EBITDA_MARGIN": _div(ebitda, revenue, 100),
                "OPERATING_MARGIN": _div(ebit, revenue, 100),
                "NET_PROFIT_MARGIN": npm,
                "RETURN_ON_EQUITY": _div(pat, avg_equity, 100),
                "RETURN_ON_ASSETS": _div(pat, avg_assets, 100),
                "RETURN_ON_CAPITAL_EMPLOYED": _div(ebit, avg_cap_employed, 100),
                # Liquidity
                "CURRENT_RATIO": _div(cur_assets, cur_liab),
                "QUICK_RATIO": _div(cur_assets - inventory, cur_liab),
                "CASH_RATIO": _div(cash_total, cur_liab),
                # Solvency
                "DEBT_TO_EQUITY": _div(gross_debt, equity),
                "NET_DEBT_TO_EQUITY": _div(net_debt, equity),
                "DEBT_TO_ASSETS": _div(gross_debt, total_assets),
                "FINANCIAL_LEVERAGE": _div(total_assets, equity),
                "INTEREST_COVERAGE": _div(ebit, fin_cost),
                "NET_DEBT_TO_EBITDA": _div(net_debt, ebitda),
                # Efficiency
                "INVENTORY_TURNOVER": inv_turn,
                "RECEIVABLE_TURNOVER": rec_turn,
                "PAYABLE_TURNOVER": pay_turn,
                "ASSET_TURNOVER": asset_turn,
                "INVENTORY_DAYS": dio,
                "RECEIVABLE_DAYS": dso,
                "PAYABLE_DAYS": dpo,
                "CASH_CONVERSION_CYCLE": ccc,
                # Cash flow quality
                "CFO_TO_PAT": _div(cfo, pat),
                "CFO_TO_EBITDA": _div(cfo, ebitda, 100),
                "CAPEX_TO_REVENUE": _div(abs(capex) if pd.notna(capex) else np.nan, revenue, 100),
                "FCF_MARGIN": _div(fcf, revenue, 100),
                # DuPont (average-balance basis, reconciles to ROE)
                "DUPONT_NET_MARGIN": npm,
                "DUPONT_ASSET_TURNOVER": asset_turn,
                "DUPONT_EQUITY_MULTIPLIER": eq_mult_avg,
                "DUPONT_CALCULATED_ROE": (npm * asset_turn * eq_mult_avg) if not any(pd.isna([npm, asset_turn, eq_mult_avg])) else np.nan,
            })
            prev = r

        out = pd.DataFrame(rows)
        if rounded:
            num_cols = out.select_dtypes(include=[np.number]).columns.drop("fiscal_year_number")
            out[num_cols] = out[num_cols].round(4)
        return out

    def get_ratios_for_year(self, fiscal_year, basis="STANDALONE"):
        df = self.get_all_ratios(basis=basis)
        sel = df[df["Fiscal Year"] == fiscal_year]
        return sel.iloc[0] if not sel.empty else None
