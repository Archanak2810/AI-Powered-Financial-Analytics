"""Red Flag Engine tests verifying rule evaluation and unpopulated disclosure handling."""

import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "04_Dashboard"))

from src.data_loader import DataLoader
from src.analytics.red_flags import RedFlagEngine


@pytest.mark.parametrize("basis", ["STANDALONE", "CONSOLIDATED"])
def test_red_flags_evaluate_cleanly(basis):
    loader = DataLoader()
    rf = RedFlagEngine(loader)
    summary, df = rf.get_summary_risk_metrics(fiscal_year="FY2025-26", basis=basis)

    assert summary["Total Rules"] == 20
    assert set(df["Severity"].unique()).issubset({"HIGH", "MEDIUM", "LOW", "INFORMATIONAL"})

    disc_rows = df[df["Rule ID"].str.startswith("RF_DISC_")]
    assert len(disc_rows) == 3
    assert (disc_rows["Actual Value"] == "Disclosure Data Not Available").all()
