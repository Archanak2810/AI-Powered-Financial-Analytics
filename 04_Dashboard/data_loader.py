"""
Apex Mobility & Engineering Ltd. - Dual-Mode Data Loader
Connects securely to PostgreSQL database via environment configuration
or defaults to packaged local CSV datasets for standalone demonstration.
"""

import os
from pathlib import Path
import pandas as pd
import numpy as np

try:
    from src.config import Config
except ImportError:
    try:
        from config import Config
    except ImportError:
        # Minimal inline fallback if config is unreachable
        class Config:
            @classmethod
            def get_database_url(cls):
                return os.environ.get("DATABASE_URL")
            @classmethod
            def get_csv_dir(cls):
                p = Path(__file__).parent.parent / "data" / "csv_data"
                return p if p.exists() else None

# Try importing sqlalchemy / psycopg2
try:
    import psycopg2
    from sqlalchemy import create_engine, text
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False


class DataLoader:
    def __init__(self, data_dir=None, db_url=None):
        self.db_url = db_url or Config.get_database_url()
        self.data_dir = Path(data_dir) if data_dir else Config.get_csv_dir()
        self.engine = None
        self.source_mode = "CSV"
        self._init_connection()

    def _init_connection(self):
        # Attempt PostgreSQL connection ONLY if db_url is explicitly configured
        if HAS_POSTGRES and self.db_url:
            try:
                eng = create_engine(self.db_url, connect_args={"connect_timeout": 3})
                with eng.connect() as conn:
                    res = conn.execute(text("SELECT current_database();")).scalar()
                    if res and res.lower() == "apex_":
                        self.engine = eng
                        self.source_mode = f"PostgreSQL (Live Database: {res})"
                        return
            except Exception as e:
                # Log connection attempt issue and fall back cleanly to CSV
                pass

        # Fallback to CSV demonstration package
        if self.data_dir and self.data_dir.exists():
            self.source_mode = "Local CSV Data Package (Self-Contained / Cloud Mode)"
        else:
            # Check secondary search paths for CSV
            candidates = [
                Path.cwd() / "data" / "csv_data",
                Path.cwd() / "04_Dashboard" / "data" / "csv_data",
                Path(__file__).parent.parent / "data" / "csv_data",
                Path(__file__).parent / "data" / "csv_data"
            ]
            for c in candidates:
                if c.exists() and (c / "financial_statements").exists():
                    self.data_dir = c
                    self.source_mode = "Local CSV Data Package (Self-Contained / Cloud Mode)"
                    return
            raise FileNotFoundError(
                "Neither PostgreSQL connection nor CSV dataset package found. "
                "Please configure DATABASE_URL in .env or provide datasets in data/csv_data/"
            )

    def get_source_mode(self):
        return self.source_mode

    def read_table(self, schema_name, table_name):
        """Reads a table from Postgres or CSV based on active mode."""
        if self.engine is not None:
            try:
                query = f'SELECT * FROM "{schema_name}"."{table_name}";'
                return pd.read_sql(query, self.engine)
            except Exception:
                # Fallback to CSV if table query fails
                pass

        if self.data_dir:
            csv_file = self.data_dir / schema_name / f"{table_name}.csv"
            if csv_file.exists():
                return pd.read_csv(csv_file)
            
            # Check for csv_templates
            tmpl = self.data_dir.parent.parent / "csv_templates" / schema_name / f"{table_name}.csv"
            if tmpl.exists():
                return pd.read_csv(tmpl)

        return pd.DataFrame()

    def get_annual_reports(self):
        """Returns the 10 annual reports joined with periods and reporting bases."""
        ar = self.read_table("annual_report", "annual_reports")
        rp = self.read_table("company_master", "reporting_periods")
        rb = self.read_table("company_master", "reporting_bases")

        if ar.empty or rp.empty or rb.empty:
            return pd.DataFrame()

        df = ar.merge(rp, on="period_id", how="inner")
        df = df.merge(rb, on="reporting_basis_id", how="inner")
        df = df.sort_values(by=["basis_code", "fiscal_year_number"]).reset_index(drop=True)
        return df

    def get_financial_line_items(self):
        """Returns standard financial line items catalog."""
        return self.read_table("financial_master", "financial_line_items")

    def get_income_statement(self, basis=None, fiscal_year=None):
        """Returns income statement lines joined with period and line item metadata."""
        isl = self.read_table("financial_statements", "income_statement_lines")
        ar = self.get_annual_reports()
        fli = self.get_financial_line_items()

        if isl.empty or ar.empty or fli.empty:
            return pd.DataFrame()

        df = isl.merge(ar, on="report_id", how="inner")
        df = df.merge(fli, on="line_item_id", how="inner")

        if basis:
            df = df[df["basis_code"] == basis]
        if fiscal_year:
            df = df[df["fiscal_year_label"] == fiscal_year]

        return df.sort_values(by=["fiscal_year_number", "line_item_id"]).reset_index(drop=True)

    def get_balance_sheet(self, basis=None, fiscal_year=None):
        """Returns balance sheet lines joined with period and line item metadata."""
        bsl = self.read_table("financial_statements", "balance_sheet_lines")
        ar = self.get_annual_reports()
        fli = self.get_financial_line_items()

        if bsl.empty or ar.empty or fli.empty:
            return pd.DataFrame()

        df = bsl.merge(ar, on="report_id", how="inner")
        df = df.merge(fli, on="line_item_id", how="inner")

        if basis:
            df = df[df["basis_code"] == basis]
        if fiscal_year:
            df = df[df["fiscal_year_label"] == fiscal_year]

        return df.sort_values(by=["fiscal_year_number", "line_item_id"]).reset_index(drop=True)

    def get_cash_flow(self, basis=None, fiscal_year=None):
        """Returns cash flow lines joined with period and line item metadata."""
        cfl = self.read_table("financial_statements", "cash_flow_lines")
        ar = self.get_annual_reports()
        fli = self.get_financial_line_items()

        if cfl.empty or ar.empty or fli.empty:
            return pd.DataFrame()

        df = cfl.merge(ar, on="report_id", how="inner")
        df = df.merge(fli, on="line_item_id", how="inner")

        if basis:
            df = df[df["basis_code"] == basis]
        if fiscal_year:
            df = df[df["fiscal_year_label"] == fiscal_year]

        return df.sort_values(by=["fiscal_year_number", "line_item_id"]).reset_index(drop=True)

    def get_audit_reports(self, basis=None):
        """Returns independent auditor opinions from annual_report.audit_reports."""
        aur = self.read_table("annual_report", "audit_reports")
        ar = self.get_annual_reports()
        if aur.empty or ar.empty:
            return pd.DataFrame()
        df = aur.merge(ar, on="report_id", how="inner")
        if basis:
            df = df[df["basis_code"] == basis]
        return df.sort_values("fiscal_year_number").reset_index(drop=True)

    def get_pivot_statement(self, statement_type, basis="STANDALONE"):
        """Returns wide pivoted DataFrame with line items as rows and fiscal years as columns."""
        st_upper = statement_type.upper()
        if st_upper == "INCOME_STATEMENT":
            df = self.get_income_statement(basis=basis)
        elif st_upper == "BALANCE_SHEET":
            df = self.get_balance_sheet(basis=basis)
        elif st_upper == "CASH_FLOW":
            df = self.get_cash_flow(basis=basis)
        else:
            return pd.DataFrame()
        if df.empty:
            return pd.DataFrame()
        piv = (
            df.pivot_table(
                index=["line_item_id", "line_item_code", "standard_label"],
                columns="fiscal_year_label",
                values="amount",
                aggfunc="sum"
            )
            .reset_index()
            .sort_values("line_item_id")
            .reset_index(drop=True)
        )
        piv.columns.name = None
        return piv
