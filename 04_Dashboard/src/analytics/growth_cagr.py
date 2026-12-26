"""
Apex Mobility & Engineering Ltd. - Growth & CAGR Engine
Computes Year-on-Year changes, percentage growth, and Compound Annual Growth Rate (CAGR).
"""

import pandas as pd
import numpy as np


class GrowthEngine:
    @staticmethod
    def calculate_yoy(series):
        """Calculates YoY percentage change for a Pandas Series ordered chronologically."""
        return ((series - series.shift(1)) / series.shift(1).abs()) * 100

    @staticmethod
    def calculate_cagr(start_val, end_val, periods):
        """Calculates Compound Annual Growth Rate."""
        if start_val is None or end_val is None or periods <= 0 or start_val <= 0 or end_val <= 0:
            return np.nan
        return ((end_val / start_val) ** (1.0 / periods) - 1.0) * 100

    @staticmethod
    def add_growth_metrics_to_table(pivot_df, fy_columns):
        """
        Takes a pivoted DataFrame with fiscal year columns and appends:
        - Absolute change (latest - earliest)
        - Total growth %
        - 4-Year CAGR %
        """
        df = pivot_df.copy()
        if len(fy_columns) < 2:
            return df

        first_col = fy_columns[0]
        last_col = fy_columns[-1]
        n_periods = len(fy_columns) - 1

        df["Absolute Change"] = df[last_col] - df[first_col]
        df["Total Growth %"] = np.where(
            df[first_col] != 0,
            ((df[last_col] - df[first_col]) / df[first_col].abs()) * 100,
            np.nan
        )

        # CAGR
        def cagr_row(r):
            v0 = r[first_col]
            vn = r[last_col]
            if v0 > 0 and vn > 0 and n_periods > 0:
                return ((vn / v0) ** (1.0 / n_periods) - 1.0) * 100
            return np.nan

        df[f"{n_periods}Y CAGR %"] = df.apply(cagr_row, axis=1)
        return df
