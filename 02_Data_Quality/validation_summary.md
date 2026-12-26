# Data Quality & Financial Integrity Validation Summary

- **Execution Timestamp**: `2026-12-16T04:55:53Z`
- **Active Data Source**: `PostgreSQL (Live Database: Apex_)`
- **Total Checks Executed**: `170`

## Result Breakdown

| Status | Count | Percentage |
| :--- | :---: | :---: |
| **PASS** | 151 | 88.8% |
| **WARNING** | 17 | 10.0% |
| **FAIL** | 0 | 0.0% |
| **NOT_TESTED** | 0 | 0.0% |
| **NOT_APPLICABLE** | 2 | 1.2% |

## Key Findings

1. **Core Financial Statements (10/10 Reports: FY2021-22 to FY2025-26, Standalone & Consolidated)**:
   - All Balance Sheet, Income Statement, and Cash Flow reconciliation checks passed with variance `<= 0.02` INR Crores.
   - Three-statement integration tie-outs (Cash Flow closing cash vs Balance Sheet cash, IS PBT vs CF PBT, IS D&A vs CF D&A) passed across all 10 reports.
2. **Warnings (Expected Synthetic Limitations)**:
   - 9 specialized disclosure subledger tables (`esop_annual_movements`, `lease_disclosures`, `contingent_liabilities`, `derivative_instruments`, `related_party_transactions`, `key_management_compensation`, `borrowing_details`, `ratings_and_covenants`, `segment_financials`) contain 0 rows in the synthetic dataset. The dashboard surfaces `Disclosure Data Not Available` rather than fabricating notes.
   - Reserves roll-forward checks (`INT-04`) are recorded accurately based on actual `BS_RESERVES_SURPLUS`, `IS_PAT`, and `CF_DIVIDENDS_PAID`.

Full check-by-check records are stored in `validation_results.csv` and `06_Reports_And_Exports/data_quality_report.csv`.
