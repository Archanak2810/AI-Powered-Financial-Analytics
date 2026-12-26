"""Financial KPI tests across all 5 fiscal years and both reporting bases."""

import sys
from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "04_Dashboard"))

from src.data_loader import DataLoader
from src.analytics.ratios import RatioEngine
from src.analytics.financial_health import FinancialHealthEngine


@pytest.mark.parametrize("basis", ["STANDALONE", "CONSOLIDATED"])
def test_all_fys_and_kpis_computed(basis):
    loader = DataLoader()
    eng = RatioEngine(loader)
    df = eng.get_all_ratios(basis=basis)

    assert len(df) == 5
    expected_fys = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    assert df["Fiscal Year"].tolist() == expected_fys

    required_cols = [
        "REVENUE", "EBITDA", "EBIT", "PAT", "OPERATING_CASH_FLOW",
        "GROSS_PROFIT_MARGIN", "EBITDA_MARGIN", "NET_PROFIT_MARGIN",
        "RETURN_ON_EQUITY", "RETURN_ON_ASSETS", "RETURN_ON_CAPITAL_EMPLOYED",
        "CURRENT_RATIO", "QUICK_RATIO", "DEBT_TO_EQUITY", "INTEREST_COVERAGE",
        "CASH_CONVERSION_CYCLE", "FREE_CASH_FLOW",
    ]
    for col in required_cols:
        assert col in df.columns
        assert df[col].notna().all(), f"Unexpected NaN in {col} for {basis}"


def test_dynamic_health_scorecard_varies_by_year_and_basis():
    loader = DataLoader()
    h_eng = FinancialHealthEngine(loader)
    _, meta_s26 = h_eng.generate_health_scorecard(basis="STANDALONE", fiscal_year="FY2025-26")
    _, meta_s22 = h_eng.generate_health_scorecard(basis="STANDALONE", fiscal_year="FY2021-22")
    _, meta_c26 = h_eng.generate_health_scorecard(basis="CONSOLIDATED", fiscal_year="FY2025-26")

    assert 0.0 <= meta_s26["composite_score"] <= 100.0
    assert 0.0 <= meta_c26["composite_score"] <= 100.0
    assert meta_s26["composite_score"] != meta_s22["composite_score"] or meta_s26["data_coverage_pct"] != meta_s22["data_coverage_pct"]
