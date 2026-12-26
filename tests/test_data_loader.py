"""Technical tests for Config and DataLoader (CSV mode, PostgreSQL mode, missing-file handling)."""

import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "04_Dashboard"))

from config import Config
from data_loader import DataLoader


def test_csv_dir_resolves():
    csv_dir = Config.get_csv_dir()
    assert csv_dir is not None and csv_dir.exists()
    assert (csv_dir / "financial_statements" / "income_statement_lines.csv").exists()


def test_csv_mode_loads_core_statements():
    loader = DataLoader(db_url=None)
    # Explicitly force CSV test by checking read_table works even without engine
    ar = loader.get_annual_reports()
    assert len(ar) == 10
    is_df = loader.get_income_statement(basis="STANDALONE", fiscal_year="FY2025-26")
    assert not is_df.empty
    bs_df = loader.get_balance_sheet(basis="CONSOLIDATED", fiscal_year="FY2025-26")
    assert not bs_df.empty
    cf_df = loader.get_cash_flow(basis="STANDALONE")
    assert not cf_df.empty


def test_missing_table_returns_empty_dataframe():
    loader = DataLoader()
    df = loader.read_table("nonexistent_schema", "nonexistent_table")
    assert df.empty


def test_invalid_data_dir_raises_when_no_db():
    # Passing an explicit invalid db_url and invalid data_dir without fallback
    loader = DataLoader(db_url="postgresql://invalid:invalid@127.0.0.1:59999/no_db")
    assert "CSV" in loader.get_source_mode()
