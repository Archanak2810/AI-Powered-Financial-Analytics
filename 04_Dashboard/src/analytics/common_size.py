"""
Apex Mobility & Engineering Ltd. - Common-Size Analysis Engine
Converts Income Statement line items to % of Revenue from Operations and
Balance Sheet line items to % of Total Assets.
"""

import pandas as pd
import numpy as np


class CommonSizeEngine:
    @staticmethod
    def compute_income_statement_common_size(piv_is, fy_columns):
        """Computes line items as % of Revenue from Operations (IS_REVENUE_OPS)."""
        df = piv_is.copy()
        rev_row = df[df["line_item_code"] == "IS_REVENUE_OPS"]
        if rev_row.empty:
            return df

        common_df = df.copy()
        for fy in fy_columns:
            base_rev = rev_row[fy].values[0]
            if base_rev and base_rev > 0:
                common_df[fy] = (df[fy] / base_rev) * 100
            else:
                common_df[fy] = np.nan
        return common_df

    @staticmethod
    def compute_balance_sheet_common_size(piv_bs, fy_columns):
        """Computes line items as % of Total Assets (BS_TOTAL_ASSETS)."""
        df = piv_bs.copy()
        assets_row = df[df["line_item_code"] == "BS_TOTAL_ASSETS"]
        if assets_row.empty:
            return df

        common_df = df.copy()
        for fy in fy_columns:
            base_assets = assets_row[fy].values[0]
            if base_assets and base_assets > 0:
                common_df[fy] = (df[fy] / base_assets) * 100
            else:
                common_df[fy] = np.nan
        return common_df
