"""Data Quality tests: Balance Sheet balance, IS subtotals, CF reconciliation, and 3-statement tie-out."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "04_Dashboard"))

from src.data_loader import DataLoader
from src.data_validator import DataValidator


def test_full_statement_validation_passes():
    loader = DataLoader()
    validator = DataValidator(loader)
    report = validator.run_full_validation()

    assert report["all_passed"] is True
    assert len(report["balance_sheet"]) == 10
    assert len(report["income_statement"]) == 10
    assert len(report["cash_flow"]) == 10
    assert (report["balance_sheet"]["Status"] == "PASSED").all()
    assert (report["income_statement"]["Status"] == "PASSED").all()
    assert (report["cash_flow"]["Status"] == "PASSED").all()
