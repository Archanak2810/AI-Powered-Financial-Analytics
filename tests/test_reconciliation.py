"""Three-statement cash and balance reconciliation tests."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "04_Dashboard"))

from src.data_loader import DataLoader
from src.data_validator import DataValidator


def test_cash_flow_ties_to_balance_sheet_cash():
    loader = DataLoader()
    cf_df = DataValidator(loader).validate_cash_flow()
    assert (cf_df["CF vs BS Variance"].abs() < 0.02).all()


def test_balance_sheet_zero_variance():
    loader = DataLoader()
    bs_df = DataValidator(loader).validate_balance_sheet()
    assert (bs_df["BS Variance"].abs() < 0.02).all()
