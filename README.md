# Apex Mobility & Engineering Ltd. — Financial Intelligence Terminal

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.34%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.18%2B-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0%2B-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An institutional-style **Financial Statement Analysis, Data Quality, Risk Screening & Financial Intelligence Terminal** built for **Apex Mobility & Engineering Ltd.** (synthetic demonstration dataset). Powered by a multi-schema PostgreSQL relational database (`Apex_`) with a self-contained CSV fallback mode, the platform provides verified SQL/Python KPI parity, executable data quality checks, rule-based screening indicators, dynamic multi-pillar health scoring, and a 7-tab Streamlit application.

---

## 1. Company Introduction & Reporting Context

**Apex Mobility & Engineering Ltd.** is a **fictional/synthetic demonstration company** representing an Indian automotive engineering and mobility components manufacturer.

- **Reporting Framework**: Indian Accounting Standards (Ind AS) — synthetic dataset calibrated for analytical demonstration.
- **Temporal Scope**: 5 financial years (**FY2021-22 to FY2025-26**), plus synthetic FY2020-21 opening balances in `stage_4d3_opening_balance_schedule`.
- **Reporting Bases**: **STANDALONE** (parent entity) and **CONSOLIDATED** (group including synthetic subsidiaries `Apex Precision Components Private Limited` and `Apex E-Mobility Systems GmbH`).
- **Currency & Unit**: Indian Rupee (`INR`) denominated in **INR Crores** (with interactive presentation scaling to Crores, Lakhs, or Millions in the dashboard).
- **Audit Records**: `annual_report.audit_reports` stores 10 synthetic records (`Meridian Assurance & Co. (Fictional)`, `UNMODIFIED`). These are synthetic test records, not real statutory audit certifications.

---

## 2. What This Project Demonstrates

- **PostgreSQL Relational Financial Modeling**: 17 schemas, 62 base tables, and 113 foreign key constraints separating master catalogs, financial statement lines, and domain subledgers.
- **Executable Data Quality Framework**: Automated structural, Balance Sheet, Income Statement, Cash Flow, and 3-statement integration checks outputting `PASS`, `FAIL`, `WARNING`, `NOT_TESTED`, and `NOT_APPLICABLE` statuses dynamically (`151 PASS`, `17 WARNING`, `2 NOT_APPLICABLE`, `0 FAIL`).
- **100% SQL / Python KPI Parity**: Unified methodology across all 13 SQL query files (`03_KPI_Queries/`) and `src/analytics/ratios.py`, verified across all 5 fiscal years and both reporting bases (`416 PASS`, `4 MATCH_NULL`, `0 FAIL`).
- **Dynamic Health Scoring & Rule-Based Screening**: Zero hardcoded scores or static grades; all 8 health pillars and 20 screening rules compute dynamically from actual database records, explicitly labeling unavailable subledgers as `Disclosure Data Not Available`.
- **7-Tab Single-Page Streamlit Terminal**: Light Institutional (default) and Premium Dark Terminal themes with synchronized global filters (`Fiscal Year`, `Reporting Basis`, `Currency`, `Presentation Unit`).

---

## 3. Architecture & Technology Stack

![System Architecture](07_Project_Assets/architecture_diagram.png)

| Layer | Technologies | Purpose |
| :--- | :--- | :--- |
| **Presentation** | Streamlit 1.34+, Plotly 5.18+, CSS3 | 7-tab single-page UI, Light/Dark themes, interactive charts, `st.html()` tables. |
| **Analytics Engine** | Pandas 2.0+, NumPy 1.24+ | Authoritative `RatioEngine`, `CommonSizeEngine`, `RedFlagEngine`, `FinancialHealthEngine`. |
| **Configuration & Loader** | `config.py`, `data_loader.py`, `python-dotenv` | Environment-driven `DATABASE_URL` connection with automatic local CSV fallback. |
| **Database** | PostgreSQL 14+ (`Apex_`), SQLAlchemy 2.0, `psycopg2-binary` | 17 schemas, 62 base tables, 113 foreign keys (`111` base DDL + `2` opening schedule FKs). |
| **Testing** | `pytest` | 13 automated tests covering loader, data quality, KPIs, reconciliation, red flags, and parity. |

![Workflow Pipeline](07_Project_Assets/workflow_diagram.png)

---

## 4. Database Structure

The PostgreSQL catalog (`Apex_`) contains **17 schemas** (15 domain schemas declared in `01_Setup/database_schema.sql`, plus `financial_integration` and `public`), **62 base tables**, and **113 foreign key constraints** (111 `REFERENCES` in `database_schema.sql` plus 2 foreign keys on `financial_statements.stage_4d3_opening_balance_schedule`).

- **27 populated tables** hold company/period masters, 81 standardized line items, 700 core statement lines (`income_statement_lines`, `balance_sheet_lines`, `cash_flow_lines`), 58 opening balance rows, 10 synthetic audit reports, and 15 red-flag rules.
- **35 unpopulated subledger tables** (e.g., `related_party_transactions`, `lease_disclosures`, `esop_annual_movements`, `borrowing_details`) are preserved in schema DDL and handled transparently in the dashboard as `Disclosure Data Not Available`.

![Entity Relationship Diagram](07_Project_Assets/er_diagram.png)

---

## 5. KPI & Red-Flag Methodology

- **Flow-to-Balance Ratios** (`ROE`, `ROA`, `ROCE`, `Asset Turnover`, `DIO`, `DSO`, `DPO`): Use **2-year average balances** `(Opening + Closing) / 2` in both SQL (`LAG()` + `stage_4d3_opening_balance_schedule`) and Python (`RatioEngine`).
- **Gross Debt**: Defined uniformly as `Long-Term Borrowings + Short-Term Borrowings + Long-Term Lease Liabilities + Short-Term Lease Liabilities`.
- **Capital Employed**: `Total Assets - Current Liabilities`.
- **Free Cash Flow**: `Operating Cash Flow - |Capital Expenditure|`.
- **Red-Flag Screening**: Evaluates 15 active rules from `red_flag_analysis.red_flag_rules` (single source of truth shared with `03_KPI_Queries/red_flag_detection.sql`) plus cash-flow and disclosure-availability checks. A threshold breach is an investigation indicator, not proof of misconduct.

---

## 6. Dashboard Modules & Verified Screenshots

All screenshots below were captured directly from the live running Streamlit application (`04_Dashboard/app.py`):

| Tab / View | Screenshot |
| :--- | :--- |
| **1. Executive Financial Overview** | ![Executive Overview](06_Reports_And_Exports/screenshots/01_executive_financial_overview.png) |
| **2. Common-Size & Cash Flow Analysis** | ![Common-Size & Cash Flow](06_Reports_And_Exports/screenshots/02_common_size_and_cash_flow.png) |
| **3. Balance Sheet Analysis** | ![Balance Sheet Analysis](06_Reports_And_Exports/screenshots/03_balance_sheet_analysis.png) |
| **4. Income Statement Analysis** | ![Income Statement Analysis](06_Reports_And_Exports/screenshots/04_income_statement_analysis.png) |
| **5. Financial Disclosures** | ![Financial Disclosures](06_Reports_And_Exports/screenshots/05_financial_disclosures.png) |
| **6. Red Flag Detection** | ![Red Flag Detection](06_Reports_And_Exports/screenshots/06_red_flag_detection.png) |
| **7. Financial Health & Conclusions** | ![Financial Health & Conclusions](06_Reports_And_Exports/screenshots/07_financial_health_conclusions.png) |
| **Data Quality Validation Results** | ![Data Quality Results](06_Reports_And_Exports/screenshots/08_data_quality_results.png) |
| **SQL vs Python KPI Parity** | ![SQL Python Reconciliation](06_Reports_And_Exports/screenshots/09_sql_python_reconciliation.png) |

---

## 7. Installation & Execution

```bash
# 1. Create and activate virtual environment
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux:        source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Configure PostgreSQL connection
cp .env.example .env
# Edit .env and set DATABASE_URL=postgresql://postgres:your_password@localhost:5432/Apex_
# If omitted, the dashboard runs automatically in self-contained CSV demonstration mode.

# 4. Launch the 7-tab dashboard
streamlit run 04_Dashboard/app.py

# 5. Run automated tests
pytest tests/ -v
```

For full PostgreSQL schema initialization and CSV import instructions, see [`01_Setup/installation_guide.md`](01_Setup/installation_guide.md) and [`01_Setup/troubleshooting.md`](01_Setup/troubleshooting.md).

---

## 8. Repository Structure

```text
Financial-Intelligence-Terminal/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── LICENSE
├── 01_Setup/                 # Installation, env setup, DDL schema, CSV import, troubleshooting
├── 02_Data_Quality/          # Data quality framework, SQL checks, dynamic validation CSV & summary
├── 03_KPI_Queries/           # 13 parameterized KPI & red-flag SQL query modules
├── 04_Dashboard/             # Streamlit app.py, config.py, data_loader.py, src/, packaged csv_data/
├── 05_Documentation/         # Methodology, KPI dictionary, DB docs, audit & testing reports
├── 06_Reports_And_Exports/   # SQL/Python parity CSV, data quality CSV, sample report, 9 screenshots
├── 07_Project_Assets/        # ER, architecture, and workflow diagrams
└── tests/                    # 6 pytest modules (13 automated tests)
```

---

## 9. Limitations & Future Enhancements

- **Synthetic Dataset**: All financial figures, growth rates, and `Meridian Assurance & Co. (Fictional)` audit records are synthetic.
- **Unpopulated Subledgers**: 35 specialized subledger tables (RPT ledger, ROU lease roll-forward, ESOP grant movements, debt maturity) have 0 rows and are surfaced as `Disclosure Data Not Available`.
- **Internal Thresholds**: Health scorecard and red-flag thresholds are illustrative analytical benchmarks rather than verified external industry peer medians.
- **Future Work**: Populate granular Ind AS subledgers, add external peer benchmarking, and support multi-currency FX translation schedules.

---

## 10. License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.
