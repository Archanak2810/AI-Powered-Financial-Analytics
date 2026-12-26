# Project Limitations & Modeling Assumptions

This document provides full academic and analytical transparency regarding the dataset characteristics, modeling assumptions, and structural boundaries of the **Financial Intelligence Terminal**.

---

## 1. Synthetic Dataset Characteristics & Fixed Margin Structure

### 1.1 The Synthetic Generation Model
The underlying dataset for Apex Mobility & Engineering Ltd. is completely synthetic, created as an authoritative benchmark for evaluating financial statement data engineering and BI dashboard design.

### 1.2 Explanation of Flat Common-Size Margins
In real-world public companies, operating margins fluctuate from year to year due to raw material cycles, pricing renegotiations, and capacity under-utilization.

In this synthetic dataset, the data generator applied a **fixed structural percentage-of-revenue model** across all 5 financial years:
- **Cost of Goods Sold (COGS)**: Modeled as exactly **64.00%** of Revenue from Operations each year.
- **EBITDA**: Modeled as exactly **16.50%** of Revenue from Operations each year.
- **EBIT**: Modeled as exactly **13.50%** of Revenue from Operations each year.
- **Employee Benefits Expense**: Modeled as exactly **9.00%** of Revenue from Operations each year.
- **Profit After Tax (PAT)**: Modeled as exactly **8.48%** of Revenue from Operations each year.

### 1.3 Uniform Compounding Growth
Underneath the constant percentage ratios, **absolute financial values grow at a uniform +12.00% annual CAGR**:
- Revenue grows from ₹1,000.00 Cr (FY22) to ₹1,573.60 Cr (FY26).
- COGS grows from ₹640.00 Cr to ₹1,007.10 Cr.
- EBITDA grows from ₹165.00 Cr to ₹259.65 Cr.
- PAT grows from ₹84.75 Cr to ₹133.36 Cr.

Because both the numerator and denominator expand at the exact same ~12% compounding rate, common-size percentage lines appear as straight horizontal lines. 

> [!TIP]
> Use the **Dual-Representation Toggle** in Tab 2 to view **Absolute Growth (₹ in Crores)**, illustrating the upward volume trajectory.

---

## 2. Auxiliary Schema Coverage & Derivations

The relational schema specifies 15 schemas and 61 base tables. 
- **Fully Populated Core**: The core 3-statement tables (`annual_reports`, `income_statement_lines`, `balance_sheet_lines`, `cash_flow_lines`, `reporting_periods`, `reporting_bases`, `financial_line_items`) contain 100% of the authoritative financial actuals (700 statement line records across 10 annual reports).
- **Auxiliary Detail Tables**: Certain specialized subledger tables (such as individual ESOP vesting tranches, derivative contract counterparties, or individual supplier ageing invoices) are unpopulated in the synthetic SQL dump.
- **Dynamic Derivations**: Where auxiliary schedules are unpopulated in the raw relational schema, the Python analytical engines (`src/analytics/debt_structure.py`, `src/analytics/segment_analysis.py`) derive consistent mathematical estimates directly from the authoritative core statement totals.

---

## 3. Scope Boundaries & Assumptions

1. **Tax Rate**: Corporate tax expense is modeled at a statutory effective rate of approximately $25.17\%$ (standard Indian corporate tax rate under Section 115BAA).
2. **Depreciation Schedule**: Straight-line depreciation is assumed across Property, Plant and Equipment (PPE), averaging $\approx 3.0\%$ of Revenue annually.
3. **Currency Invariant**: All monetary values are reported in Indian Rupees (INR) with presentation units in Crores ($1\text{ Cr} = 10\text{ Million INR}$). No multi-currency foreign exchange revaluations are simulated.
