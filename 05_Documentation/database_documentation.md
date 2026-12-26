# Database Architecture & Data Dictionary

## 1. Relational Database Overview

The **Apex Mobility & Engineering Ltd.** database (`Apex_`) is structured in PostgreSQL 14+ following 3rd Normal Form (3NF) principles. It cleanly separates corporate governance, Chart of Accounts master definitions, and statement line items across three dedicated schemas:

1. **`company_master`**: Multi-entity corporate registry, fiscal periods, and reporting basis definitions.
2. **`financial_master`**: Standardized Chart of Accounts, line item taxonomies, and classification rules.
3. **`financial_statements`**: Granular annual report line-item actuals across Income Statement, Balance Sheet, and Cash Flow statements.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       RELATIONAL ENTITY RELATIONSHIPS                       │
│                                                                             │
│   company_master.companies                                                  │
│         │ (1:N)                                                             │
│         ▼                                                                   │
│   annual_report.annual_reports ───◄ company_master.reporting_periods        │
│         │                                                                   │
│         ├───────────────┬───────────────┐                                   │
│         ▼ (1:N)         ▼ (1:N)         ▼ (1:N)                             │
│   financial_statements. income_statement_lines                              │
│   financial_statements. balance_sheet_lines                                 │
│   financial_statements. cash_flow_lines                                     │
│         ▲                               ▲                                   │
│         └───────────────┬───────────────┘                                   │
│                         │ (N:1)                                             │
│   financial_master.financial_line_items                                     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Schema Breakdown & Table Manifest

### Schema: `company_master`
| Table Name | Primary Key | Description | Record Count |
| :--- | :--- | :--- | :---: |
| **`companies`** | `company_id` | Master record for Apex Mobility & Engineering Ltd. (CIN, incorporation, status). | 1 |
| **`reporting_periods`** | `period_id` | Defines 5 fiscal years (`FY2021-22` to `FY2025-26`) with date bounds and numeric sequence. | 5 |
| **`reporting_bases`** | `reporting_basis_id` | Identifies reporting scope: `STANDALONE` (unconsolidated) vs `CONSOLIDATED` (group). | 2 |
| **`currencies`** | `currency_id` | Currency master (`INR` - Indian Rupee). | 1 |

### Schema: `financial_master`
| Table Name | Primary Key | Description | Record Count |
| :--- | :--- | :--- | :---: |
| **`financial_line_items`** | `line_item_id` | Standardized Chart of Accounts (COA) catalog specifying unique code, label, statement type, normal balance, and parent-child hierarchy. | 81 |
| **`line_item_mappings`** | `mapping_id` | Cross-report mapping linking annual report instances to line item metadata. | 810 |
| **`statement_types`** | `statement_type_id` | Classifies lines into `INCOME_STATEMENT`, `BALANCE_SHEET`, or `CASH_FLOW`. | 3 |

### Schema: `annual_report`
| Table Name | Primary Key | Description | Record Count |
| :--- | :--- | :--- | :---: |
| **`annual_reports`** | `report_id` | Header table for the 10 published reports (5 years $\times$ 2 bases) tracking filing status and presentation units. | 10 |
| **`audit_reports`** | `audit_report_id` | Statutory auditor details, audit opinions (`UNMODIFIED`), and key audit matters. | 10 |

### Schema: `financial_statements`
| Table Name | Primary Key | Description | Record Count |
| :--- | :--- | :--- | :---: |
| **`income_statement_lines`** | `(report_id, line_item_id)` | Granular P&L line actuals (Revenue, COGS, OpEx, Depreciation, Tax, PAT). | 250 |
| **`balance_sheet_lines`** | `(report_id, line_item_id)` | Granular Balance Sheet line actuals (Assets, Equity, Borrowings, Working Capital). | 290 |
| **`cash_flow_lines`** | `(report_id, line_item_id)` | Granular Cash Flow statement actuals (CFO, CFI, CFF, CapEx, Closing Cash). | 160 |

---

## 3. Key Foreign Keys & Integrity Constraints

1. `financial_statements.income_statement_lines`
   - `FOREIGN KEY (report_id) REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE`
   - `FOREIGN KEY (line_item_id) REFERENCES financial_master.financial_line_items(line_item_id)`
2. `financial_statements.balance_sheet_lines`
   - `FOREIGN KEY (report_id) REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE`
   - `FOREIGN KEY (line_item_id) REFERENCES financial_master.financial_line_items(line_item_id)`
3. `financial_statements.cash_flow_lines`
   - `FOREIGN KEY (report_id) REFERENCES annual_report.annual_reports(report_id) ON DELETE CASCADE`
   - `FOREIGN KEY (line_item_id) REFERENCES financial_master.financial_line_items(line_item_id)`

---

## 4. Performance Indexes

- `idx_isl_report_line`: Composite index on `financial_statements.income_statement_lines(report_id, line_item_id)`.
- `idx_bsl_report_line`: Composite index on `financial_statements.balance_sheet_lines(report_id, line_item_id)`.
- `idx_cfl_report_line`: Composite index on `financial_statements.cash_flow_lines(report_id, line_item_id)`.
- `idx_fli_code`: B-tree index on `financial_master.financial_line_items(line_item_code)`.
