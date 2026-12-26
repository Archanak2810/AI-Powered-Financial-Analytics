# Automated Testing & Validation Report

**Project**: Financial Intelligence Terminal – Apex Mobility & Engineering Ltd.  
**Test Execution Date**: December 26, 2026  
**Environment**: Windows, Python 3.13.12, Streamlit 1.66.1, PostgreSQL 18.4 (`Apex_`)

---

## 1. Test Execution Summary

| Test Suite / Gate | Scope | Result | Details |
| :--- | :--- | :---: | :--- |
| **Python Syntax Compilation** | `python -m compileall -q 04_Dashboard tests` | **PASS** | Exit code 0 across all dashboard and test modules. |
| **Pytest Suite (CSV Mode)** | `pytest tests/ -v` (sandboxed, no DB) | **PASS** | **13 passed in 5.35s** (0 failed, 0 skipped). |
| **Pytest Suite (PostgreSQL Mode)** | `pytest tests/ -v` (live `Apex_` DB) | **PASS** | **13 passed in 6.45s** (0 failed, 0 skipped). |
| **Streamlit AppTest (All Views)** | `AppTest.from_file('04_Dashboard/app.py')` | **PASS** | `errors=0` across Tabs 1–7, `dq`, and `parity`. |
| **KPI SQL Execution** | All 13 files in `03_KPI_Queries/*.sql` | **PASS** | All 13 files executed cleanly against PostgreSQL `Apex_`. |
| **Data Quality Checks** | `scripts/run_data_quality_checks.py` | **PASS (with Warnings)** | **151 PASS**, **17 WARNING**, **2 NOT_APPLICABLE**, **0 FAIL** (170 total checks). |
| **SQL vs Python KPI Parity** | `scripts/run_sql_python_parity.py` | **PASS** | **416 PASS**, **4 MATCH_NULL** (FY2021-22 YoY growth), **0 FAIL** (420 total comparisons). |
| **Live Screenshot Visual Check** | Chrome CDP capture on `http://localhost:8505/` | **PASS** | 9/9 PNGs captured (165 KB–254 KB) and visually inspected; zero tracebacks or raw HTML. |

---

## 2. Detailed Notes on Warnings, `NOT_APPLICABLE`, and `MATCH_NULL`

- **Data Quality Warnings (17)**:
  - `DISC-001` through `DISC-009` (9 warnings): Granular disclosure subledgers (`esop_annual_movements`, `lease_disclosures`, `contingent_liabilities`, `derivative_instruments`, `related_party_transactions`, `key_management_compensation`, `borrowing_details`, `ratings_and_covenants`, `segment_financials`) contain 0 rows in the synthetic dataset. The dashboard handles these honestly by displaying `Disclosure Data Not Available`.
  - `INT-04` (8 warnings across FY2022-23 to FY2025-26, Standalone & Consolidated): Reserves & Surplus roll-forward (`Closing Reserves - (Prev Reserves + PAT - Dividends Paid)`) shows non-zero variance reflecting synthetic other comprehensive income / reserve adjustments not itemized in a separate SOCIE schedule.
- **Data Quality `NOT_APPLICABLE` (2)**:
  - `INT-04` for `FY2021-22` (Standalone & Consolidated): Initial reporting year has no prior-year actual closing reserves.
- **SQL/Python Parity `MATCH_NULL` (4)**:
  - `REVENUE_GROWTH` and `PAT_GROWTH` for `FY2021-22` (Standalone & Consolidated) return `NULL` / `NaN` in both SQL and Python because no prior-year income statement exists.
- **Unimplemented / Untested Items**:
  - Fresh clean-room `pip install` inside a new `.venv` and `psql -f 01_Setup/database_import.sql` into a blank database were not executed end-to-end in this session; `database_schema.sql` and `database_import.sql` were verified against the existing live `Apex_` catalog.
