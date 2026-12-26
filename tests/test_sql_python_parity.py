"""Automated SQL vs Python KPI parity verification test."""

from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
RECON_CSV = ROOT / "06_Reports_And_Exports" / "sql_python_reconciliation.csv"


def test_sql_python_reconciliation_report_passes():
    assert RECON_CSV.exists(), "Run scripts/run_sql_python_parity.py first."
    df = pd.read_csv(RECON_CSV)
    assert len(df) == 420
    fails = df[df["reconciliation_status"] == "FAIL"]
    assert fails.empty, f"Found SQL/Python parity failures:\n{fails}"
    assert (df["reconciliation_status"].isin(["PASS", "MATCH_NULL"])).all()
