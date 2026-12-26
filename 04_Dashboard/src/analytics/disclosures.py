"""
Apex Mobility & Engineering Ltd. - Financial Disclosures Module
Processes ESOP schemes, Ind AS 116 lease obligations, Related-party affiliations,
Borrowings, and handles unpopulated subledgers transparently with 'Data Not Available'.
"""

import pandas as pd
import numpy as np


class DisclosuresEngine:
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_esop_disclosure(self):
        """Returns registered ESOP schemes and dilution status."""
        schemes = self.loader.read_table("equity_esop", "esop_schemes")
        movements = self.loader.read_table("equity_esop", "esop_annual_movements")

        has_movements = len(movements) > 0
        return {
            "has_schemes": len(schemes) > 0,
            "schemes_df": schemes,
            "has_movements": has_movements,
            "movements_df": movements if has_movements else None,
            "status_note": "Approved ESOP Schemes active under Board governance. Detailed annual grant/exercise subledger schedule is unpopulated in the synthetic database ('Data Not Available')."
        }

    def get_lease_disclosure(self, basis="STANDALONE"):
        """Returns Ind AS 116 lease liabilities from Balance Sheet and contract schedule status."""
        bs_df = self.loader.get_balance_sheet(basis=basis)
        piv = bs_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

        years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
        active_fys = [c for c in years if c in piv.index]

        records = []
        for fy in active_fys:
            lt = piv.loc[fy, "BS_LEASE_LIABILITIES_LT"] if "BS_LEASE_LIABILITIES_LT" in piv.columns else 0.0
            st = piv.loc[fy, "BS_LEASE_LIABILITIES_ST"] if "BS_LEASE_LIABILITIES_ST" in piv.columns else 0.0
            tot = lt + st
            records.append({
                "Fiscal Year": fy,
                "Non-Current Lease Liabilities (₹ Cr)": round(lt, 2),
                "Current Lease Liabilities (₹ Cr)": round(st, 2),
                "Total Lease Obligations (₹ Cr)": round(tot, 2)
            })

        lease_disclosures_tbl = self.loader.read_table("leases_derivatives", "lease_disclosures")
        has_granular = len(lease_disclosures_tbl) > 0

        return {
            "reported_leases_df": pd.DataFrame(records),
            "has_contract_details": has_granular,
            "contract_df": lease_disclosures_tbl if has_granular else None,
            "status_note": "Reported Ind AS 116 lease liabilities are recognized on the Balance Sheet. Granular ROU asset additions/depreciation roll-forward schedule is unpopulated in the synthetic database ('Data Not Available')."
        }

    def get_related_party_disclosure(self):
        """Returns related party master list and governance disclosures."""
        rp_master = self.loader.read_table("related_parties", "related_party_master")
        rp_tx = self.loader.read_table("related_parties", "related_party_transactions")
        kmc = self.loader.read_table("related_parties", "key_management_compensation")

        return {
            "has_master": len(rp_master) > 0,
            "master_df": rp_master,
            "has_transactions": len(rp_tx) > 0,
            "transactions_df": rp_tx if len(rp_tx) > 0 else None,
            "has_kmc": len(kmc) > 0,
            "kmc_df": kmc if len(kmc) > 0 else None,
            "status_note": "Related party entities registered under Ind AS 24. Transaction ledger items and itemized KMC breakdown are unpopulated in the synthetic database ('Data Not Available')."
        }

    def get_debt_disclosure(self, basis="STANDALONE"):
        """Returns reported borrowings structure and ratings/covenants status."""
        bs_df = self.loader.get_balance_sheet(basis=basis)
        is_df = self.loader.get_income_statement(basis=basis)
        cf_df = self.loader.get_cash_flow(basis=basis)

        piv_bs = bs_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_is = is_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")
        piv_cf = cf_df.pivot_table(index="fiscal_year_label", columns="line_item_code", values="amount")

        years = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
        active_fys = [c for c in years if c in piv_bs.index]

        records = []
        for fy in active_fys:
            lt = piv_bs.loc[fy, "BS_LONG_TERM_BORROWINGS"]
            st = piv_bs.loc[fy, "BS_SHORT_TERM_BORROWINGS"]
            tot = lt + st
            fin = piv_is.loc[fy, "IS_FINANCE_COST"]
            cff_borrow = piv_cf.loc[fy, "CF_BORROWINGS_NET"]
            records.append({
                "Fiscal Year": fy,
                "Long-Term Borrowings (₹ Cr)": round(lt, 2),
                "Short-Term Borrowings (₹ Cr)": round(st, 2),
                "Total Borrowings (₹ Cr)": round(tot, 2),
                "Finance Costs (₹ Cr)": round(fin, 2),
                "Net Borrowing Inflow / (Outflow) (₹ Cr)": round(cff_borrow, 2)
            })

        covenants = self.loader.read_table("debt_finance", "ratings_and_covenants")
        return {
            "debt_schedule_df": pd.DataFrame(records),
            "has_covenants": len(covenants) > 0,
            "covenants_df": covenants if len(covenants) > 0 else None,
            "status_note": "Borrowing facilities and annual financing costs fully tracked via Balance Sheet and Cash Flow. Individual bank facility terms and rating agency covenant disclosures are unpopulated in the synthetic database ('Data Not Available')."
        }

    def get_other_disclosures(self):
        """Returns asset classes, contingent liabilities, and derivative status."""
        classes = self.loader.read_table("fixed_assets", "asset_classes")
        contingencies = self.loader.read_table("leases_derivatives", "contingent_liabilities")
        derivatives = self.loader.read_table("leases_derivatives", "derivative_instruments")

        return {
            "asset_classes_df": classes,
            "has_contingencies": len(contingencies) > 0,
            "contingencies_df": contingencies if len(contingencies) > 0 else None,
            "has_derivatives": len(derivatives) > 0,
            "derivatives_df": derivatives if len(derivatives) > 0 else None
        }
