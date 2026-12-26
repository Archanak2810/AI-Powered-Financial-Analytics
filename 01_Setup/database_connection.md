# Database Connection Architecture

This document describes how the **Financial Intelligence Terminal** interfaces with PostgreSQL using SQLAlchemy 2.0, manages connection pools, handles error states, and gracefully fails over to the packaged CSV fallback engine.

---

## 1. Dual-Engine Data Architecture

To ensure high availability across development workstations, corporate on-premise networks, and cloud hosting environments (such as Streamlit Community Cloud), the application implements a **Dual-Mode Data Loader** pattern (`DataLoader` in `src/data_loader.py`):

```
                       ┌─────────────────────────┐
                       │   Streamlit Dashboard   │
                       └────────────┬────────────┘
                                    │
                                    ▼
                       ┌─────────────────────────┐
                       │   DataLoader Factory    │
                       └────────────┬────────────┘
                                    │
                 ┌──────────────────┴──────────────────┐
                 ▼                                     ▼
      [Mode 1: Live PostgreSQL]              [Mode 2: Packaged CSV]
      • PostgreSQL 14/15/16                  • High-speed Pandas CSVs
      • SQLAlchemy 2.0 Engine                • Zero-dependency offline
      • Schema-aware relational SQL          • Exact numerical replica
```

---

## 2. SQLAlchemy 2.0 Engine Configuration

The database engine connects using `psycopg2-binary` driver via SQLAlchemy.

### Connection Parameters
- **Pool Size**: `5` concurrent connections.
- **Max Overflow**: `10` temporary connection bursts.
- **Pool Timeout**: `30` seconds.
- **Pool Recycle**: `1800` seconds (30 minutes) to prevent stale socket dropouts.
- **Client Encoding**: `utf-8`.

### Code Implementation (`src/data_loader.py` snippet):
```python
from sqlalchemy import create_engine

engine = create_engine(
    database_url,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
    client_encoding="utf8"
)
```

---

## 3. Database Schema Overview

The `Apex_` PostgreSQL database comprises **17 schemas** (15 domain schemas declared in `01_Setup/database_schema.sql`, plus `financial_integration` and `public`) and **62 base tables** with **113 foreign key constraints** (111 `REFERENCES` in the base DDL plus 2 foreign keys on `financial_statements.stage_4d3_opening_balance_schedule`).

Core populated schemas used by the terminal include:

1. **`company_master`**:
   - `companies`: Company corporate identity, CIN, incorporation date, registered office.
   - `currencies`, `dataset_metadata`: Presentation currency (`INR`) and dataset metadata.
   - `reporting_periods`: 5 financial years (`FY2021-22` to `FY2025-26`) with period start/end dates.
   - `reporting_bases`: `STANDALONE` (Unconsolidated) and `CONSOLIDATED` reporting definitions.

2. **`annual_report`**:
   - `annual_reports`: 10 annual report headers (5 FYs × 2 reporting bases).
   - `audit_reports`: 10 synthetic auditor opinion records (`Meridian Assurance & Co. (Fictional)`).
   - `accounting_policies`, `annual_report_sections`, `source_documents`: Report structure and metadata.

3. **`financial_master`**:
   - `financial_line_items`: Standardized catalog of 81 financial line items (`line_item_code`, `standard_label`, `statement_type`).
   - `classification_rules`, `line_item_mappings`, `metric_master`: Mapping rules and 25 KPI definitions.

4. **`financial_statements`**:
   - `income_statement_lines` (250 rows): Line-level P&L actuals.
   - `balance_sheet_lines` (290 rows): Line-level Balance Sheet actuals.
   - `cash_flow_lines` (160 rows): Line-level Cash Flow statement actuals.
   - `stage_4d3_opening_balance_schedule` (58 rows): Synthetic FY2020-21 opening balances for FY2021-22.

5. **Disclosure & Domain Schemas** (`equity_esop`, `related_parties`, `fixed_assets`, `leases_derivatives`, `debt_finance`, `working_capital`, `segment_analysis`, `consolidation`, `red_flag_analysis`, `financial_metrics`, `synthetic_practice`):
   - Master reference tables (`esop_schemes`, `related_party_master`, `asset_classes`, `business_segments`, `red_flag_rules`) are populated; detailed transaction subledgers are unpopulated in this synthetic dump and handled gracefully as `Disclosure Data Not Available`.

---

## 4. Connection Verification Script

To verify your PostgreSQL connection independently of Streamlit, run the following command:

```bash
python -c "
from src.data_loader import DataLoader
loader = DataLoader()
print(f'Data Source Mode: {loader.source_mode}')
if loader.source_mode == 'POSTGRES':
    print('✅ Successfully connected to PostgreSQL: Apex_')
    reports = loader.get_annual_reports()
    print(f'Loaded {len(reports)} reporting statement packages.')
else:
    print('⚠️ Running in CSV fallback mode.')
"
```
