# Project Revision Audit Report

**Project**: Financial Intelligence Terminal – Apex Mobility & Engineering Ltd.  
**Audit Date**: November 28, 2026  
**Auditor**: Lead Financial Systems Engineer & Quantitative Architect  
**Status**: Initial Pre-Execution & Catalog Audit  

---

## 1. Executive Summary

This Revision Audit Report provides a comprehensive evaluation of the initial project artifacts, relational schemas in PostgreSQL (`Apex_`), data ingestion mechanisms, financial analytical models, SQL procedures, and user interface components.

The objective of this revision is to transition the Financial Intelligence Terminal from an initial working prototype into an enterprise-grade, institutional-quality, fully reproducible GitHub portfolio repository with verified mathematical parity between SQL queries and Python analytics engines, dynamic scoring models, robust data validation, and complete technical documentation.

---

## 2. Catalog & Architecture Audit Findings

### 2.1 Database Schema & Table Count Verification
* **Claimed in Initial Docs**: 3 schemas or 15 schemas; 61 tables.
* **Actual PostgreSQL Catalog**:
  * **17 Schemas** total: 15 domain schemas (`annual_report`, `company_master`, `consolidation`, `debt_finance`, `equity_esop`, `financial_master`, `financial_metrics`, `financial_statements`, `fixed_assets`, `leases_derivatives`, `red_flag_analysis`, `related_parties`, `segment_analysis`, `synthetic_practice`, `working_capital`), plus `financial_integration` (transitional schema) and `public`.
  * **62 Base Tables** total across the schemas.
  * **Populated Tables**: 27 tables containing 2,059 financial statement rows and structural master records.
  * **Unpopulated Subledgers**: 35 specialized subledger tables (e.g., related-party transactions, lease disclosures, derivative schedules, ESOP movements).

### 2.2 Foreign Key Count Mystery Resolution (111 vs 113)
* **Initial Observation**: The base DDL script (`Generic_Synthetic_Financial_Analysis_DDL_Final.sql`) contains 111 `REFERENCES` clauses, whereas PostgreSQL `information_schema.table_constraints` returns 113 foreign keys.
* **Verified Root Cause**: 
  * The 61 base tables in the DDL define 111 `REFERENCES` constraints.
  * During Stage 4d3 financial engineering, a 62nd table was created: `financial_statements.stage_4d3_opening_balance_schedule` (58 rows) to store opening balance sheet items for FY2021-22.
  * This table contains exactly **2 foreign key constraints**:
    1. `fk_stage4d3_line_item`: `FOREIGN KEY (line_item_id) REFERENCES financial_master.financial_line_items(line_item_id)`
    2. `stage_4d3_opening_balance_schedule_source_report_id_fkey`: `FOREIGN KEY (source_report_id) REFERENCES annual_report.annual_reports(report_id)`
  * Calculation: $111 + 2 = 113$. The catalog truth is mathematically reconciled and documented.

---

## 3. Discrepancy Matrix: Problems, Proposed Corrections, Affected Files & Validation Methods

| Item # | Identified Problem / Anti-Pattern | Root Cause | Proposed Correction | Affected Files | Validation Method |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AUD-01** | **Nested CSV Data Directory** | Data files in dashboard folder are located at `csv_data/csv_data/` instead of `csv_data/`. | Enhance `DataLoader` with multi-path resolution and symlink/flatten structure. | `src/data_loader.py`, `04_Dashboard/data_loader.py` | Unit tests verifying ingestion of all 27 tables in standalone CSV mode. |
| **AUD-02** | **Hardcoded Local Database Fallback** | `data_loader.py` previously fell back to a hardcoded local `postgresql://postgres:<password>@localhost:5432/Apex_` connection string. | Remove hardcoded credentials. Support strict `.env` / `DATABASE_URL` parsing with fallback to CSV package. | `src/data_loader.py`, `04_Dashboard/config.py` | Connection test without environment variables confirms clean fallback to CSV. |
| **AUD-03** | **Hardcoded Financial Health Scores** | Static integer scores (88, 92, 82, 74, 80, 95, 65, 98) in `financial_health.py`. | Implement continuous scoring functions based on transparent, defensible financial thresholds. | `src/analytics/financial_health.py`, `src/tabs/tab7_...py` | Verify that scores change dynamically when underlying ratios vary across FYs. |
| **AUD-04** | **Debt Definition Inconsistency** | Python `RatioEngine` includes Lease Liabilities in Gross Debt, but `red_flag_detection.sql` omitted them. | Standardize Gross Debt formula: `Borrowings (LT + ST) + Lease Liabilities (LT + ST)` across SQL and Python. | `03_KPI_Queries/red_flag_detection.sql`, `03_KPI_Queries/solvency_ratios.sql` | Reconciliation script confirms 0% variance between SQL and Python Debt-to-Equity. |
| **AUD-05** | **Flow-to-Balance Discrepancy** | SQL used closing balance for ROE/ROA/DSO, while Python used 2-year average balances. | Standardize to 2-year average balances using `LAG()` window functions in SQL and `prior_bs` in Python. | `03_KPI_Queries/profitability_ratios.sql`, `03_KPI_Queries/efficiency_ratios.sql`, `src/analytics/ratios.py` | Parity test across all 5 FYs with `< 0.01` tolerance. |
| **AUD-06** | **Hardcoded Standalone Basis in SQL** | SQL queries had fixed filter `WHERE rb.basis_code = 'STANDALONE'`. | Parameterize queries with dynamic basis and fiscal year filtering. | All 13 SQL files in `03_KPI_Queries/` | Execute all queries for both `STANDALONE` and `CONSOLIDATED` reporting bases. |
| **AUD-07** | **Missing/Incomplete Disclosures Handling** | Raw HTML rendering or empty subledger errors in Tab 5. | Implement graceful `"Disclosure Data Not Available"` fallbacks for unpopulated subledgers. | `src/tabs/tab5_financial_disclosures.py` | Visual inspection of Tab 5 ensuring zero tracebacks and clean status banners. |
| **AUD-08** | **Streamlit Version Specification** | `requirements.txt` specifies `streamlit>=1.30.0`, but code uses `st.html()` introduced in `1.34.0`. | Update `requirements.txt` to `streamlit>=1.34.0`. | `requirements.txt`, `01_Setup/environment_setup.md` | Fresh environment installation test. |
| **AUD-09** | **Audit Evidence Integrity** | Documentation claimed unverified audit opinions. | Read actual opinions from `annual_report.audit_reports` (Meridian Assurance, UNMODIFIED, Fictional). | `src/analytics/financial_health.py`, `05_Documentation/database_documentation.md` | Verification of 10 audit report rows joined with period metadata. |
| **AUD-10** | **Error Screenshots in Gallery** | Screenshots included UI tracebacks (`KeyError: 'primary'`) and unrendered HTML. | Capture 9 pixel-perfect screenshots directly from live app using Chrome headless. | `06_Reports_And_Exports/screenshots/` | Visual audit of all captured images. |

---

## 4. Verification & Quality Gates

Each phase of the correction will be verified against the following criteria:
1. **Zero Hardcoding**: Financial ratios, health scores, and red flag triggers must be derived from underlying database data.
2. **100% SQL/Python Parity**: Critical KPIs across 5 fiscal years and 2 reporting bases must agree within numerical tolerance (`0.01`).
3. **Automated Testing Gate**: All unit and integration tests in `tests/` must pass (`pytest`).
4. **Clean Code & Security**: Zero database passwords or private connection strings committed to the repository.
